// DuckDB 2.0.0-only C202 native-open implementation.
#include "c202_existing_open.hpp"

#include "duckdb/main/capi/capi_internal.hpp"
#include "duckdb/common/file_system.hpp"
#include "duckdb/common/virtual_file_system.hpp"
#include "duckdb/main/config.hpp"
#include "duckdb/main/extension_helper.hpp"

#include <cerrno>
#include <cstring>
#include <dlfcn.h>
#include <exception>
#include <fcntl.h>
#include <limits>
#include <limits.h>
#include <sys/stat.h>
#include <sys/types.h>
#include <unistd.h>

namespace c202_existing_open {
namespace {

[[noreturn]] void Fail(const std::string &what) {
	throw duckdb::IOException("C202 admitted VFS: " + what);
}

[[noreturn]] void FailErrno(const std::string &what) {
	const auto error = errno;
	throw duckdb::IOException("C202 admitted VFS: " + what + ": " + std::strerror(error));
}

void CloseNoThrow(int &fd) {
	if (fd != -1) {
		(void)::close(fd);
		fd = -1;
	}
}

void RequireRegular(const struct stat &st, const std::string &what) {
	if (!S_ISREG(st.st_mode)) {
		Fail(what + " is not a regular file");
	}
}

void RequireIdentity(const struct stat &st, FileIdentity expected, const std::string &what) {
	RequireRegular(st, what);
	if (static_cast<uint64_t>(st.st_dev) != expected.device || static_cast<uint64_t>(st.st_ino) != expected.inode) {
		Fail(what + " identity does not match the admitted file");
	}
}

class AdmittedFileHandle final : public duckdb::FileHandle {
public:
	AdmittedFileHandle(duckdb::FileSystem &file_system, std::string path, int fd, duckdb::FileOpenFlags flags)
	    : FileHandle(file_system, std::move(path), std::move(flags)), fd(fd) {
	}
	~AdmittedFileHandle() override {
		Close();
	}

	void Close() override {
		CloseNoThrow(fd);
	}

	int fd;
	duckdb::idx_t position = 0;
};

class AdmittedFileSystem final : public duckdb::FileSystem {
public:
	AdmittedFileSystem(std::string primary_path, FileIdentity expected)
	    : primary_path_(std::move(primary_path)), expected_(expected) {
		if (primary_path_.empty() || primary_path_[0] != '/') {
			Fail("primary path is not absolute");
		}
		const auto separator = primary_path_.find_last_of('/');
		if (separator == std::string::npos || separator + 1 >= primary_path_.size()) {
			Fail("primary path has no file name");
		}
		parent_path_ = primary_path_.substr(0, separator == 0 ? 1 : separator);
		primary_name_ = primary_path_.substr(separator + 1);
		if (primary_name_ == "." || primary_name_ == ".." || primary_name_.find('/') != std::string::npos) {
			Fail("primary file name is invalid");
		}

		// The caller's canonical-path admission is repeated here. realpath also
		// rejects a dangling component; it is not used as the future authority.
		char resolved[PATH_MAX];
		if (!::realpath(primary_path_.c_str(), resolved) || primary_path_ != resolved) {
			Fail("primary path is not canonical at native admission");
		}
		parent_fd_ = ::open(parent_path_.c_str(), O_RDONLY | O_DIRECTORY | O_CLOEXEC | O_NOFOLLOW);
		if (parent_fd_ == -1) {
			FailErrno("cannot open primary parent directory");
		}
		struct stat parent_stat {};
		if (::fstat(parent_fd_, &parent_stat) != 0 || !S_ISDIR(parent_stat.st_mode)) {
			CloseNoThrow(parent_fd_);
			Fail("primary parent is not a directory");
		}

		// This pins the admission to an FD-level identity before DuckDB's
		// FileExists branch can choose CREATE_NEW_FILE.
		int primary_fd = OpenAt(primary_name_, O_RDONLY | O_CLOEXEC | O_NOFOLLOW, false, false, false);
		CloseNoThrow(primary_fd);
	}

	~AdmittedFileSystem() override {
		CloseNoThrow(parent_fd_);
	}

	std::string GetName() const override {
		return "C202AdmittedExistingFileSystem";
	}

	duckdb::unique_ptr<duckdb::FileHandle> OpenFile(const std::string &path, duckdb::FileOpenFlags flags,
	                                                duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		flags.Verify();
		const auto kind = Classify(path);
		if (flags.DirectIO()) {
			// DatabaseHandle defaults to BUFFERED_IO. Rejecting direct IO avoids a
			// platform-specific alternative opening path; MemoryMapFile is rejected below.
			Fail("DIRECT_IO is not admitted");
		}
		if (flags.Compression() != duckdb::FileCompressionType::UNCOMPRESSED) {
			Fail("compressed file opens are not admitted");
		}
		if (kind == Kind::PRIMARY && (flags.CreateFileIfNotExists() || flags.OverwriteExistingFile() ||
		                              flags.ExclusiveCreate() || flags.OpenForAppending())) {
			Fail("primary open requested creation, overwrite, exclusive creation, or append");
		}
		if (!flags.OpenForReading() && !flags.OpenForWriting()) {
			Fail("open requested neither read nor write");
		}

		int open_flags = O_CLOEXEC | O_NOFOLLOW;
		if (flags.OpenForReading() && flags.OpenForWriting()) {
			open_flags |= O_RDWR;
		} else if (flags.OpenForWriting()) {
			open_flags |= O_WRONLY;
		} else {
			open_flags |= O_RDONLY;
		}
		if (kind != Kind::PRIMARY && (flags.CreateFileIfNotExists() || flags.OverwriteExistingFile())) {
			open_flags |= O_CREAT;
		}
		if (flags.ExclusiveCreate()) {
			open_flags |= O_EXCL;
		}
		if (flags.OpenForAppending()) {
			open_flags |= O_APPEND;
		}

		const bool may_create = kind != Kind::PRIMARY && (open_flags & O_CREAT);
		const bool may_truncate = kind != Kind::PRIMARY && flags.OverwriteExistingFile();
		int fd = OpenAt(NameFor(kind), open_flags, may_create, may_truncate, flags.ReturnNullIfNotExists());
		if (fd == -1) {
			return nullptr;
		}
		try {
			AcquireLock(fd, path, flags.Lock());
			return duckdb::make_uniq<AdmittedFileHandle>(*this, path, fd, flags);
		} catch (...) {
			CloseNoThrow(fd);
			throw;
		}
	}

	duckdb::unique_ptr<duckdb::MemoryMappedFile>
	MemoryMapFile(const duckdb::OpenFileInfo &, duckdb::FileOpenFlags, const duckdb::MMapOptions &,
	              duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		// No mapping bypass exists. A caller selecting IO_MODE=MMAP fails closed.
		Fail("MMAP is disabled for admitted files");
	}

	void Read(duckdb::FileHandle &handle, void *buffer, int64_t bytes, duckdb::idx_t location) override {
		ReadFully(FD(handle), buffer, bytes, location);
	}

	void Write(duckdb::FileHandle &handle, void *buffer, int64_t bytes, duckdb::idx_t location) override {
		WriteFully(FD(handle), buffer, bytes, location);
	}

	int64_t Read(duckdb::FileHandle &handle, void *buffer, int64_t bytes) override {
		auto &admitted = FD(handle);
		auto result = ::read(admitted.fd, buffer, CheckedSize(bytes));
		if (result < 0) {
			FailErrno("read failed");
		}
		admitted.position += static_cast<duckdb::idx_t>(result);
		return result;
	}

	int64_t Write(duckdb::FileHandle &handle, void *buffer, int64_t bytes) override {
		auto &admitted = FD(handle);
		auto result = ::write(admitted.fd, buffer, CheckedSize(bytes));
		if (result < 0) {
			FailErrno("write failed");
		}
		admitted.position += static_cast<duckdb::idx_t>(result);
		return result;
	}

	bool Trim(duckdb::FileHandle &, duckdb::idx_t, duckdb::idx_t) override {
		// BUFFERED_IO does not need hole punching. Returning false preserves the
		// optional FileSystem contract without handing a path to another backend.
		return false;
	}

	int64_t GetFileSize(duckdb::FileHandle &handle) override {
		return Stat(FD(handle).fd, handle.GetPath()).st_size;
	}

	duckdb::timestamp_t GetLastModifiedTime(duckdb::FileHandle &handle) override {
		return duckdb::Timestamp::FromEpochSeconds(Stat(FD(handle).fd, handle.GetPath()).st_mtime);
	}

	duckdb::FileType GetFileType(duckdb::FileHandle &handle) override {
		(void)handle;
		return duckdb::FileType::FILE_TYPE_REGULAR;
	}

	duckdb::FileMetadata Stats(duckdb::FileHandle &handle) override {
		const auto stat = Stat(FD(handle).fd, handle.GetPath());
		duckdb::FileMetadata result;
		result.file_size = stat.st_size;
		result.last_modification_time = duckdb::Timestamp::FromEpochSeconds(stat.st_mtime);
		result.file_type = duckdb::FileType::FILE_TYPE_REGULAR;
		result.device_id = static_cast<duckdb::idx_t>(stat.st_dev);
		result.file_id = static_cast<duckdb::idx_t>(stat.st_ino);
		result.version_tag = std::to_string(stat.st_dev) + ":" + std::to_string(stat.st_ino);
		return result;
	}

	duckdb::optional<duckdb::FileMetadata>
	GetStatsIfExists(const duckdb::OpenFileInfo &file, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		// Use the same openat path as real opens; never stat a pathname through a
		// separate filesystem operation.
		auto handle = OpenFile(file.path, duckdb::FileFlags::FILE_FLAGS_READ |
		                                      duckdb::FileFlags::FILE_FLAGS_NULL_IF_NOT_EXISTS);
		if (!handle) {
			return duckdb::nullopt;
		}
		return Stats(*handle);
	}

	void Truncate(duckdb::FileHandle &handle, int64_t size) override {
		if (size < 0 || ::ftruncate(FD(handle).fd, static_cast<off_t>(size)) != 0) {
			FailErrno("truncate failed");
		}
	}

	bool DirectoryExists(const std::string &directory, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		return directory == parent_path_;
	}
	void CreateDirectory(const std::string &, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		Fail("directory creation is not admitted");
	}
	bool CreateDirectoryExtended(const std::string &, const duckdb::CreateDirectoryOptions &,
	                             duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		Fail("directory creation is not admitted");
	}
	void CreateDirectoriesRecursive(const std::string &, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		Fail("directory creation is not admitted");
	}
	void RemoveDirectory(const std::string &, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		Fail("directory removal is not admitted");
	}
	bool RemoveDirectoryExtended(const std::string &, const duckdb::RemoveDirectoryOptions &,
	                             duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		Fail("directory removal is not admitted");
	}

	void MoveFile(const std::string &source, const std::string &target,
	              duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		const auto source_kind = Classify(source);
		const auto target_kind = Classify(target);
		if (source_kind == Kind::PRIMARY || target_kind == Kind::PRIMARY) {
			Fail("moving the primary is not admitted");
		}
		if (::renameat(parent_fd_, NameFor(source_kind).c_str(), parent_fd_, NameFor(target_kind).c_str()) != 0) {
			FailErrno("anchored sidecar rename failed");
		}
	}

	bool FileExists(const std::string &path, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		const auto kind = Classify(path);
		struct stat stat {};
		if (::fstatat(parent_fd_, NameFor(kind).c_str(), &stat, AT_SYMLINK_NOFOLLOW) != 0) {
			if (errno == ENOENT) {
				if (kind == Kind::PRIMARY) {
					Fail("admitted primary disappeared before open");
				}
				return false;
			}
			FailErrno("anchored file existence check failed");
		}
		if (kind == Kind::PRIMARY) {
			RequireIdentity(stat, expected_, "primary pathname");
		} else {
			RequireRegular(stat, "sidecar pathname");
		}
		return true;
	}

	bool IsPipe(const std::string &path, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		(void)Classify(path);
		return false;
	}

	void RemoveFile(const std::string &path, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		RemoveSidecar(path, false);
	}
	bool TryRemoveFile(const std::string &path, duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		return RemoveSidecar(path, true);
	}
	void RemoveFiles(const duckdb::vector<std::string> &paths,
	                 duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		for (const auto &path : paths) {
			(void)RemoveSidecar(path, true);
		}
	}

	void FileSync(duckdb::FileHandle &handle) override {
		if (::fsync(FD(handle).fd) != 0) {
			FailErrno("fsync failed");
		}
	}
	void AbortFileWrite(duckdb::FileHandle &handle) override {
		// No staging implementation exists; close the already anchored FD.
		handle.Close();
	}

	void Seek(duckdb::FileHandle &handle, duckdb::idx_t location) override {
		auto &admitted = FD(handle);
		if (::lseek(admitted.fd, static_cast<off_t>(location), SEEK_SET) == static_cast<off_t>(-1)) {
			FailErrno("seek failed");
		}
		admitted.position = location;
	}
	void Reset(duckdb::FileHandle &handle) override {
		Seek(handle, 0);
	}
	duckdb::idx_t SeekPosition(duckdb::FileHandle &handle) override {
		auto &admitted = FD(handle);
		auto position = ::lseek(admitted.fd, 0, SEEK_CUR);
		if (position == static_cast<off_t>(-1)) {
			FailErrno("seek position failed");
		}
		admitted.position = static_cast<duckdb::idx_t>(position);
		return admitted.position;
	}
	bool CanSeek() override {
		return true;
	}
	duckdb::FileWriteMode GetWriteMode(duckdb::FileHandle &) override {
		return duckdb::FileWriteMode::POSITIONAL;
	}
	bool OnDiskFile(duckdb::FileHandle &) override {
		return true;
	}
	bool IsLocalFileSystem() const override {
		return true;
	}

	std::string PathSeparator(const std::string &) override {
		return "/";
	}
	std::string CanonicalizePath(const std::string &path,
	                             duckdb::optional_ptr<duckdb::FileOpener> = nullptr) override {
		(void)Classify(path);
		return path;
	}
	bool CanHandleFile(const std::string &path) override {
		return path == primary_path_ || path == SidecarPath(Kind::WAL) || path == SidecarPath(Kind::CHECKPOINT) ||
		       path == SidecarPath(Kind::RECOVERY);
	}

private:
	enum class Kind { PRIMARY, WAL, CHECKPOINT, RECOVERY };

	Kind Classify(const std::string &path) const {
		if (path == primary_path_) {
			return Kind::PRIMARY;
		}
		if (path == SidecarPath(Kind::WAL)) {
			return Kind::WAL;
		}
		if (path == SidecarPath(Kind::CHECKPOINT)) {
			return Kind::CHECKPOINT;
		}
		if (path == SidecarPath(Kind::RECOVERY)) {
			return Kind::RECOVERY;
		}
		Fail("path is outside the admitted primary/sidecar set");
	}

	std::string SidecarPath(Kind kind) const {
		return primary_path_ + Suffix(kind);
	}
	std::string NameFor(Kind kind) const {
		return primary_name_ + Suffix(kind);
	}
	static const char *Suffix(Kind kind) {
		switch (kind) {
		case Kind::PRIMARY:
			return "";
		case Kind::WAL:
			return ".wal";
		case Kind::CHECKPOINT:
			return ".wal.checkpoint";
		case Kind::RECOVERY:
			return ".wal.recovery";
		}
		Fail("unknown admitted file kind");
	}

	int OpenAt(const std::string &name, int flags, bool may_create, bool truncate, bool return_null_if_missing) {
		if (name.find('/') != std::string::npos || name == "." || name == "..") {
			Fail("attempted open has a non-basename component");
		}
		const int fd = ::openat(parent_fd_, name.c_str(), flags, 0600);
		if (fd == -1) {
			if (return_null_if_missing && errno == ENOENT) {
				return -1;
			}
			FailErrno("anchored open failed");
		}
		try {
			struct stat opened {};
			if (::fstat(fd, &opened) != 0) {
				FailErrno("fstat of opened file failed");
			}
			RequireRegular(opened, "opened file");
			if (name == primary_name_) {
				RequireIdentity(opened, expected_, "opened primary");
			}
			// fstatat on the retained directory FD guarantees this FD is still
			// associated with the admitted directory entry, not a symlink target.
			struct stat named {};
			if (::fstatat(parent_fd_, name.c_str(), &named, AT_SYMLINK_NOFOLLOW) != 0 || !S_ISREG(named.st_mode) ||
			    named.st_dev != opened.st_dev || named.st_ino != opened.st_ino) {
				Fail("opened file is no longer the anchored directory entry");
			}
			if (truncate && ::ftruncate(fd, 0) != 0) {
				FailErrno("anchored sidecar truncate failed");
			}
			return fd;
		} catch (...) {
			int close_fd = fd;
			CloseNoThrow(close_fd);
			throw;
		}
	}

	bool RemoveSidecar(const std::string &path, bool ignore_missing) {
		const auto kind = Classify(path);
		if (kind == Kind::PRIMARY) {
			Fail("removing the primary is not admitted");
		}
		if (::unlinkat(parent_fd_, NameFor(kind).c_str(), 0) == 0) {
			return true;
		}
		if (ignore_missing && errno == ENOENT) {
			return false;
		}
		FailErrno("anchored sidecar removal failed");
	}

	static size_t CheckedSize(int64_t bytes) {
		if (bytes < 0 || static_cast<uint64_t>(bytes) > std::numeric_limits<size_t>::max()) {
			Fail("invalid I/O size");
		}
		return static_cast<size_t>(bytes);
	}
	static void ReadFully(AdmittedFileHandle &handle, void *buffer, int64_t bytes, duckdb::idx_t offset) {
		char *out = static_cast<char *>(buffer);
		auto remaining = CheckedSize(bytes);
		while (remaining != 0) {
			auto result = ::pread(handle.fd, out, remaining, static_cast<off_t>(offset));
			if (result <= 0) {
				if (result == 0) {
					Fail("unexpected end of admitted file");
				}
				FailErrno("positional read failed");
			}
			out += result;
			offset += static_cast<duckdb::idx_t>(result);
			remaining -= static_cast<size_t>(result);
		}
	}
	static void WriteFully(AdmittedFileHandle &handle, void *buffer, int64_t bytes, duckdb::idx_t offset) {
		const char *in = static_cast<const char *>(buffer);
		auto remaining = CheckedSize(bytes);
		while (remaining != 0) {
			auto result = ::pwrite(handle.fd, in, remaining, static_cast<off_t>(offset));
			if (result <= 0) {
				FailErrno("positional write failed");
			}
			in += result;
			offset += static_cast<duckdb::idx_t>(result);
			remaining -= static_cast<size_t>(result);
		}
	}
	static struct stat Stat(int fd, const std::string &path) {
		struct stat stat {};
		if (::fstat(fd, &stat) != 0) {
			FailErrno("fstat failed for " + path);
		}
		RequireRegular(stat, "opened handle");
		return stat;
	}
	static AdmittedFileHandle &FD(duckdb::FileHandle &handle) {
		return handle.Cast<AdmittedFileHandle>();
	}
	static void AcquireLock(int fd, const std::string &path, duckdb::FileLockType mode) {
		if (mode == duckdb::FileLockType::NO_LOCK) {
			return;
		}
		struct flock lock {};
		lock.l_type = mode == duckdb::FileLockType::READ_LOCK ? F_RDLCK : F_WRLCK;
		lock.l_whence = SEEK_SET;
		if (::fcntl(fd, F_SETLK, &lock) != 0) {
			FailErrno("advisory lock failed for " + path);
		}
	}

	std::string primary_path_;
	std::string parent_path_;
	std::string primary_name_;
	FileIdentity expected_;
	int parent_fd_ = -1;
};

} // namespace

Opened OpenExistingShared(const std::string &canonical_primary, FileIdentity expected) {
	// DuckDB stores DBConfig's exact VFS ownership. Do not install the admitted
	// FS directly: the DatabaseInstance assumes config.file_system is a VFS.
	duckdb::DBConfig config;
	// Keep native extension loading and discovery disabled. C209's authenticated
	// local RW administrator may nevertheless use ordinary local filesystem
	// operations (notably ATTACH) on explicit SQL. `enable_external_access` must
	// remain enabled for DuckDB to open an attached local database; this is not
	// an extension-loading bypass.
	config.options.load_extensions = false;
	config.options.use_temporary_directory = false;
	config.SetOptionByName("autoload_known_extensions", duckdb::Value::BOOLEAN(false));
	config.SetOptionByName("autoinstall_known_extensions", duckdb::Value::BOOLEAN(false));
	config.SetOptionByName("enable_external_access", duckdb::Value::BOOLEAN(true));

	// The admitted filesystem is a VFS subsystem, not the VFS default. It owns
	// the identity-pinned primary and its WAL sidecars; every other local path
	// intentionally retains DuckDB's standard local filesystem behavior.
	auto file_system = duckdb::make_uniq<duckdb::VirtualFileSystem>();
	file_system->RegisterSubSystem(duckdb::make_uniq<AdmittedFileSystem>(canonical_primary, expected));
	config.file_system = std::move(file_system);

	Opened result;
	result.database = std::make_unique<duckdb::DuckDB>(canonical_primary, &config);
	// The Stage 1 catalog uses JSON and core functions (including CURRENT_TIMESTAMP).
	// This API searches only the compiled-in registry, without resolving, installing,
	// autoloading, or loading an extension file.
	for (const auto *extension : {"core_functions", "json"}) {
		if (duckdb::ExtensionHelper::LoadExtension(*result.database, extension) !=
		    duckdb::ExtensionLoadResult::LOADED_EXTENSION) {
			Fail(std::string("the pinned DuckDB library must statically link ") + extension);
		}
	}
	result.ro = std::make_unique<duckdb::Connection>(*result.database);
	result.rw = std::make_unique<duckdb::Connection>(*result.database);
	return result;
}

} // namespace c202_existing_open

namespace {

// DuckDB's 2.0.0 SourceID() reports precisely these ten characters for the
// pinned d54cbbe3df17e8e5ce68312f483b4155836112aa build, not a variable
// prefix accepted from some other build. Check the C API and C++ engine symbols
// come from the same linked image before constructing the internal wrapper.
bool TrustedLinkedDuckDB() noexcept {
	const char *source = duckdb::DuckDB::SourceID();
	const char *cpp_version = duckdb::DuckDB::LibraryVersion();
	const char *c_version = duckdb_library_version();
	if (!source || std::strcmp(source, "d54cbbe3df") != 0 || !cpp_version ||
	    std::strcmp(cpp_version, "v2.0.0") != 0 || !c_version || std::strcmp(c_version, "v2.0.0") != 0) {
		return false;
	}
	Dl_info engine {}, capi {}, close_api {}, connect_api {}, allocator {};
	return dladdr(reinterpret_cast<const void *>(&duckdb::DuckDB::SourceID), &engine) != 0 &&
	       dladdr(reinterpret_cast<const void *>(&duckdb_library_version), &capi) != 0 &&
	       dladdr(reinterpret_cast<const void *>(&duckdb_close), &close_api) != 0 &&
	       dladdr(reinterpret_cast<const void *>(&duckdb_connect), &connect_api) != 0 &&
	       dladdr(reinterpret_cast<const void *>(&duckdb_malloc), &allocator) != 0 && engine.dli_fbase &&
	       engine.dli_fbase == capi.dli_fbase && engine.dli_fbase == close_api.dli_fbase &&
	       engine.dli_fbase == connect_api.dli_fbase && engine.dli_fbase == allocator.dli_fbase;
}

void SetError(char **out_error, const char *message) noexcept {
	if (!out_error) {
		return;
	}
	const size_t length = std::strlen(message);
	char *buffer = static_cast<char *>(duckdb_malloc(length + 1));
	if (buffer) {
		std::memcpy(buffer, message, length + 1);
		*out_error = buffer;
	}
}

} // namespace

extern "C" duckdb_state anechoic_c202_open_existing(const char *path, uint64_t device, uint64_t inode,
                                                     duckdb_database *out, char **out_error) noexcept {
	if (out) {
		*out = nullptr;
	}
	if (out_error) {
		*out_error = nullptr;
	}
	try {
		if (!out || !path || !*path) {
			SetError(out_error, "C202 existing open requires a path and database output");
			return DuckDBError;
		}
		if (!TrustedLinkedDuckDB()) {
			SetError(out_error, "C202 existing open requires the pinned DuckDB 2.0.0 linked build");
			return DuckDBError;
		}
		auto opened = c202_existing_open::OpenExistingShared(path, {device, inode});
		// Both temporary C++ connections refer to this exact database. Destroy
		// them before publishing the C handle; duckdb_connect creates its own.
		opened.ro.reset();
		opened.rw.reset();
		auto wrapper = std::make_unique<duckdb::DatabaseWrapper>();
		duckdb::unique_ptr<duckdb::DuckDB> ownership(opened.database.release());
		wrapper->database = std::move(ownership);
		*out = reinterpret_cast<duckdb_database>(wrapper.release());
		return DuckDBSuccess;
	} catch (const std::exception &e) {
		SetError(out_error, e.what());
	} catch (...) {
		SetError(out_error, "C202 existing open failed with an unknown native exception");
	}
	return DuckDBError;
}
