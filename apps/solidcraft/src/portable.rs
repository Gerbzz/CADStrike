//! Windows portable ZIP settings isolation, enabled when `portable.txt` sits beside the executable.

use std::io::Write as _;
use std::path::{Path, PathBuf};

/// The marker file a portable CADStrike package ships beside `cadstrike.exe`.
pub(crate) const PORTABLE_MARKER: &str = "portable.txt";

/// The adjacent settings and data folder used in portable mode.
pub(crate) const PORTABLE_DATA_DIR: &str = "CADStrikeData";

/// Returns the marker path when `dir` holds a regular `portable.txt` file.
pub(crate) fn portable_marker(dir: &Path) -> Option<PathBuf> {
    let marker = dir.join(PORTABLE_MARKER);
    marker.is_file().then_some(marker)
}

/// Proves `dir` is writable using a short-lived exclusive probe file.
pub(crate) fn probe(dir: &Path) -> std::io::Result<()> {
    std::fs::create_dir_all(dir)?;
    let probe_path = dir.join(format!(".portable-write-test-{}", std::process::id()));
    let mut file = std::fs::OpenOptions::new().write(true).create_new(true).open(&probe_path)?;
    let written = file.write_all(&[0]).and_then(|()| file.sync_all());
    drop(file);
    let removed = std::fs::remove_file(&probe_path);
    written?;
    removed
}

/// Selects `<exe_dir>/CADStrikeData` when `<exe_dir>/portable.txt` is present and writable.
pub(crate) fn directory_in(exe_dir: &Path) -> std::io::Result<Option<PathBuf>> {
    if portable_marker(exe_dir).is_none() {
        return Ok(None);
    }
    let data = exe_dir.join(PORTABLE_DATA_DIR);
    probe(&data)?;
    Ok(Some(data))
}

/// Checks beside the running executable for portable mode.
pub(crate) fn directory_next_to_exe() -> Result<Option<PathBuf>, String> {
    let Ok(exe) = std::env::current_exe() else {
        return Ok(None);
    };
    let Some(exe_dir) = exe.parent() else {
        return Ok(None);
    };
    directory_in(exe_dir).map_err(|e| format!("portable mode ({}) could not open {}: {e}", exe_dir.display(), PORTABLE_DATA_DIR))
}

#[cfg(test)]
#[allow(clippy::unwrap_used)]
mod tests {
    use super::*;

    struct Temp(PathBuf);

    impl Temp {
        fn new(name: &str) -> Self {
            let root = std::env::temp_dir().join(format!("cadstrike-portable-{}-{name}", std::process::id()));
            let _ = std::fs::remove_dir_all(&root);
            std::fs::create_dir_all(&root).unwrap();
            Self(root)
        }
    }

    impl Drop for Temp {
        fn drop(&mut self) {
            let _ = std::fs::remove_dir_all(&self.0);
        }
    }

    #[test]
    fn absent_marker_does_not_enable_portable_mode() {
        let temp = Temp::new("absent");
        assert_eq!(directory_in(&temp.0).unwrap(), None);
        assert!(!temp.0.join(PORTABLE_DATA_DIR).exists());
    }

    #[test]
    fn marker_selects_adjacent_cadstrike_data_folder() {
        let temp = Temp::new("present");
        std::fs::write(temp.0.join(PORTABLE_MARKER), "portable").unwrap();
        let data = directory_in(&temp.0).unwrap().unwrap();
        assert_eq!(data, temp.0.join(PORTABLE_DATA_DIR));
        assert!(data.is_dir());
    }
}
