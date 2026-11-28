use std::{fs, os::unix::fs::symlink, path::Path};

use crate::{Result, capture::Capture};

use super::{MANIFEST, with_temp_project, write_manifest};

#[test]
fn uses_exact_root_names_and_refuses_reserved_controls() -> Result<()> {
    with_temp_project(|root| {
        write_manifest(root)?;
        let path = Path::new(MANIFEST);
        let exact = root.join("_anechoic_test");
        let different = root.join("_anechoic_TEST");
        fs::create_dir(&different)?;
        assert!(Capture::new(root, path, true).is_err());
        fs::rename(different, &exact)?;
        assert_eq!(Capture::new(root, path, true)?.control, exact);

        let different = MANIFEST.replace("test", "TEST");
        assert!(Capture::new(root, Path::new(&different), true).is_err());
        let link = root.join(".anechoic_other");
        symlink(&exact, &link)?;
        assert!(Capture::new(root, path, true).is_err());
        fs::remove_file(link)?;

        let manifest = root.join(path);
        let raw = fs::read_to_string(&manifest)?;
        fs::write(manifest, raw.replace("name='Test'", "name='Runtime'"))?;
        fs::create_dir(root.join("_anechoic_runtime"))?;
        assert!(Capture::new(root, path, true).is_err());
        Ok(())
    })
}
