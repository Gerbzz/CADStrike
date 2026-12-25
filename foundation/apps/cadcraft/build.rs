//! Windows only: embed the approved local CADStrike icon and version info into `cadstrike.exe`.
//! Elsewhere a no-op except emitting `CADCRAFT_BUILT_VERSION`.

#[path = "src/build_channel.rs"]
mod build_channel;

fn main() {
    println!("cargo:rerun-if-changed=build.rs");
    println!("cargo:rerun-if-changed=src/build_channel.rs");
    println!("cargo:rerun-if-changed=../../../assets/branding/CADStrike.ico");
    println!("cargo:rerun-if-env-changed=CADCRAFT_REQUIRE_WINRES");
    println!("cargo:rerun-if-env-changed=CADCRAFT_BUILD_SHA");
    println!("cargo:rerun-if-env-changed=CADCRAFT_BUILD_CHANNEL");
    println!("cargo:rerun-if-env-changed=CADCRAFT_VERSION");
    println!("cargo:rerun-if-env-changed=CADCRAFT_BUILD_LABEL");
    println!("cargo:rustc-check-cfg=cfg(cadcraft_nightly_v1)");
    let nightly = match std::env::var("CADCRAFT_BUILD_CHANNEL").as_deref() {
        Ok("nightly-v1") => {
            println!("cargo:rustc-cfg=cadcraft_nightly_v1");
            true
        }
        Ok("stable" | "") | Err(std::env::VarError::NotPresent) => false,
        _ => {
            eprintln!("unsupported CADCRAFT_BUILD_CHANNEL (expected stable or nightly-v1)");
            std::process::exit(1);
        }
    };
    let crate_version = std::env::var("CARGO_PKG_VERSION").unwrap_or_default();
    let feed_identity = std::env::var("CADCRAFT_VERSION").ok();
    let label = std::env::var("CADCRAFT_BUILD_LABEL").ok();
    let built_version = match build_channel::built_version(nightly, &crate_version, feed_identity.as_deref(), label.as_deref()) {
        Ok(version) => version,
        Err(message) => {
            eprintln!("{message}");
            std::process::exit(1);
        }
    };
    println!("cargo:rustc-env=CADCRAFT_BUILT_VERSION={built_version}");

    if std::env::var("CARGO_CFG_TARGET_OS").as_deref() != Ok("windows") {
        return;
    }
    let icon = std::path::PathBuf::from(std::env::var_os("OUT_DIR").expect("Cargo supplies OUT_DIR")).join("cadstrike.ico");
    std::fs::write(&icon, include_bytes!("../../../assets/branding/CADStrike.ico")).expect("write approved CADStrike icon");
    let mut res = winresource::WindowsResource::new();
    // winresource 0.1.31 escapes apostrophes in paths, breaking rc.exe under paths containing
    // apostrophes (e.g., "User's Profile"). Emit the quoted RC ICON line directly, escaping only backslashes/quotes.
    let icon_path = icon.to_string_lossy().replace('\\', "\\\\").replace('"', "\"\"");
    res.append_rc_content(&format!("1 ICON \"{icon_path}\"\n"));
    res.set("ProductName", if nightly { "CADStrike Nightly" } else { "CADStrike" })
        .set("FileDescription", if nightly { "CADStrike Nightly 2D drafting app" } else { "CADStrike local 2D drafting app, based on CADCraft" })
        .set("CompanyName", "PWDS / Neil Gerbe")
        .set(
            "LegalCopyright",
            "CADCraft code copyright (c) 2026 ArtCraft Team and contributors; MIT OR Apache-2.0. CADStrike changes separately attributed.",
        )
        .set("OriginalFilename", "cadstrike.exe")
        .set("InternalName", "cadstrike");
    if nightly {
        res.set("ProductVersion", &built_version);
    }
    if let Err(e) = res.compile() {
        if std::env::var_os("CADCRAFT_REQUIRE_WINRES").is_some() {
            eprintln!("embedding Windows resources failed: {e}");
            std::process::exit(1);
        }
        println!("cargo:warning=cadstrike.exe built without icon/version resources: {e}");
    }
}
