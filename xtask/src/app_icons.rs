//! CADStrike app icons are managed via approved first-party PWDS branding assets under
//! `assets/branding/` (`CADStrike.png`, `CADStrike.ico`, `CADStrike-128.rgba`) and verified by
//! `scripts/check_approved_branding.py`.
use std::path::Path;

pub fn run(root: &Path) -> Result<(), String> {
    let ico = root.join("assets/branding/CADStrike.ico");
    let png = root.join("assets/branding/CADStrike.png");
    if !ico.is_file() || !png.is_file() {
        return Err("missing approved assets/branding/CADStrike.{png,ico}; run scripts/generate_windows_icon.py".into());
    }
    Ok(())
}
