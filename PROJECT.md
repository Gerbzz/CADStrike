# CADStrike

CADStrike is a local 2D technical drafting desktop application in the PWDS Strike Suite, built on a nested Rust foundation workspace with DXF/DWG interoperability, geometric constraints, dimensions, layers, and legacy `.cadstrike` bracket/disk sketch import.

## Architecture

This repository contains two separate Cargo workspaces:

- **Primary desktop (`foundation/Cargo.toml`)** — Package and binary `cadstrike` (`foundation/apps/cadcraft/`), built on `eframe`, `egui`, and `wgpu`. Provides the 2D drawing engine (`cadcraft-engine`), file I/O (`cadcraft-io`), rendering (`cadcraft-render`), constraint solver (`cadcraft-constraints`), UI shell (`cadcraft-ui-egui`), CLI (`cadcraft-cli`), and strict legacy `.cadstrike` v1 importer (`cadstrike-project`).
- **Retained legacy workflow (`Cargo.toml`)** — The original first-party bracket/disk editor (`cadstrike-ui`), capture helper (`cadstrike-capture`), and STL reference exporter CLI (`cadstrike`). Kept separate so existing `.cadstrike` v1 projects remain readable and exportable.

Always pass `--manifest-path foundation/Cargo.toml` (or use `scripts/Start-CADStrike.ps1`) when targeting the primary desktop binary.

## Upstream Baseline

- **Upstream repository:** `https://github.com/storytold/cadcraft`
- **Pinned tag & commit:** `v0.22.1` (`2b505d02fd714ca60a0221af0cc5bd2a581531e9`)
- **Shared library dependencies:** Pinned via `foundation/Cargo.toml` and `foundation/Cargo.lock` (`craft-libs`, forked `egui`, forked `winit`, and `acadrust` for DWG support).
- **Licensing & notices:** Upstream foundation code is dual-licensed under `MIT OR Apache-2.0` (`foundation/LICENSE-MIT`, `foundation/LICENSE-APACHE`, `foundation/NOTICE`, `foundation/ATTRIBUTION.md`). DWG support links `acadrust` under `MPL-2.0` (`foundation/licenses/dwg/`). Approved first-party Strike branding artwork under `assets/branding/` is separate from the donor MIT/Apache grant; see `foundation/STRIKE-REDISTRIBUTION-NOTES.md`.

## Strike Branding & Customizations

- **Identity & artwork:** `CADStrike` display name, `local.cadstrike` app/window ID, approved transparent 512x512 logo (`assets/branding/CADStrike.png`), 128x128 RGBA window icon (`assets/branding/CADStrike-128.rgba`), and multi-frame Windows icon (`assets/branding/CADStrike.ico`). Verified by `scripts/check_approved_branding.py`.
- **Windows resources:** `foundation/apps/cadcraft/build.rs` embeds `CADStrike.ico` and `CADStrike` `VERSIONINFO` metadata with apostrophe-safe quoting for `rc.exe`; enforced via `CADCRAFT_REQUIRE_WINRES=1`.
- **Isolated data & IPC paths:**
  - Platform settings: `%APPDATA%\CADStrike` (Windows), `~/Library/Application Support/CADStrike` (macOS), `$XDG_CONFIG_HOME/cadstrike` or `~/.config/cadstrike` (Linux/BSD).
  - Portable mode (when `portable.txt` sits beside `cadstrike.exe`): `CADStrikeData` alongside the executable.
  - Windows single-instance socket: `%LOCALAPPDATA%\CADStrike`.
  - Log file: `<settings>/logs/cadstrike.log` (rotated).
  - Nightly profile isolation (`foundation/apps/cadcraft/src/profile_root.rs`) explicitly forbids touching upstream ArtCraft/CADCraft install and profile paths.
- **Disabled upstream services:** Upstream `craft-update` self-update checks (`updates_ui::disable_updates()`), upstream ArtCraft Launcher agent switch hooks, and upstream Discord links in native menus are disabled or removed. Updates are managed externally through PWDS Strike Launcher.
- **Legacy sketch import:** Dedicated `File -> Import CADStrike sketch` flow (`cadstrike-project` + `strikeimportsketch` engine command) imports `.cadstrike` v1 sketches into a separate unsaved metric 2D drawing with stable source-ID mapping while leaving source files untouched.

## Build & Release Workflow

### Local Windows Development

Use the launcher script from the repository root:

```powershell
.\scripts\Start-CADStrike.ps1 -PlanOnly   # inspect workspace, binary, and Git SHA stamp
.\scripts\Start-CADStrike.ps1 -BuildOnly  # compile foundation desktop without launching
.\scripts\Start-CADStrike.ps1             # build if needed and launch CADStrike
```

Manual Cargo invocation:

```powershell
$env:CADCRAFT_REQUIRE_WINRES = '1'
$env:CADCRAFT_BUILD_SHA = (git rev-parse --short=12 HEAD)
cargo build --locked --manifest-path foundation/Cargo.toml --package cadstrike --bin cadstrike --target-dir foundation/target
```

### Automated Windows Release

`.github/workflows/release-windows.yml` runs on `windows-latest` via `workflow_dispatch` or `v*` tag pushes:

1. Verifies the approved branding contract (`scripts/check_approved_branding.py`).
2. Builds `cadstrike.exe` (`x86_64-pc-windows-msvc`, `--release --locked`, static CRT via `+crt-static`, embedded icon and `VERSIONINFO`).
3. Verifies PE x64 GUI subsystem headers and `CADStrike` Windows `VERSIONINFO`.
4. Packages a portable `CADStrike-windows-x64.zip` containing `cadstrike.exe`, `portable.txt`, `README.md`, `PROJECT.md`, donor/MPL-2.0/font license notices, and branding provenance.
5. Emits `build-manifest.json` with version, commit SHA, binary size/SHA-256, and archive size/SHA-256.
6. Uploads the `CADStrike-windows-x64` workflow artifact and publishes a GitHub Release on `v*` tags.
