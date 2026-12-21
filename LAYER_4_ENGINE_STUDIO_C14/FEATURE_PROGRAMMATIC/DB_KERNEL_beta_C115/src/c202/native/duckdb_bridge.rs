use super::{ExistingOnlyOpen, FileIdentity, Result};
use crate::database::Database;
use libduckdb_sys as d;
use std::{
    ffi::{CStr, CString, c_char},
    os::unix::ffi::OsStrExt,
    path::Path,
    ptr,
};

unsafe extern "C" {
    fn anechoic_c202_open_existing(
        path: *const c_char,
        device: u64,
        inode: u64,
        out: *mut d::duckdb_database,
        out_error: *mut *mut c_char,
    ) -> d::duckdb_state;
}

pub(in crate::c202) struct DuckDbExistingOpen;

impl ExistingOnlyOpen for DuckDbExistingOpen {
    fn open_existing(&self, path: &Path, expected: FileIdentity, extension: &str) -> Result<Database> {
        if !extension.is_empty() {
            return Err("C202 existing-only DB does not admit an extension directory".into());
        }
        let path = CString::new(path.as_os_str().as_bytes())?;
        let mut raw = ptr::null_mut();
        let mut error = ptr::null_mut();
        // The bridge initializes the C API handle and transfers error memory
        // owned by DuckDB. It cannot unwind across this call.
        let status = unsafe {
            anechoic_c202_open_existing(
                path.as_ptr(),
                expected.device,
                expected.inode,
                &mut raw,
                &mut error,
            )
        };
        let message = if error.is_null() {
            None
        } else {
            let message = unsafe { CStr::from_ptr(error) }.to_string_lossy().into_owned();
            unsafe { d::duckdb_free(error.cast()) };
            Some(message)
        };
        if status != 0 || raw.is_null() {
            if !raw.is_null() {
                unsafe { d::duckdb_close(&mut raw) };
            }
            return Err(message.unwrap_or_else(|| "C202 native existing-only open failed".into()).into());
        }
        Ok(unsafe { Database::from_c202_raw(raw) })
    }
}
