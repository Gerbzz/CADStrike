# CADStrike Foundation Source Scope

- **Upstream repository:** `https://github.com/storytold/cadcraft`
- **Upstream base commit:** `2b505d02fd714ca60a0221af0cc5bd2a581531e9` (`v0.22.1`, 2026-12-25)
- **Previous base commit:** `c57879a5c8f5e3a6be574a820add5e28eb25e9b1` (`v0.5.0`)
- **Upstream delta pulled:** +5,938 commits (per `suite-audit/media_3d.md`)
- **Upgrade branch:** `upgrade/craft-20261225` (baseline `archive/pre-20261225` at `7f180576eb41671349116643a9bf59452b70d451`)

## Stripped upstream artifacts

- `foundation/.github/`
- `foundation/AGENTS.md`
- `foundation/CLAUDE.md`
- `foundation/.coderabbit.yaml`
- `foundation/sonar-project.properties`
- `foundation/docs/brand/`
- `foundation/assets/app-icon/`
- Upstream `craft-update` self-updater and startup/manual update checks (`disable_updates()`)
- Upstream ArtCraft Launcher `AgentSwitch::watch` hook

## Replayed first-party Strike customizations

- `foundation/crates/cadstrike-project/` — strict `.cadstrike` v1 bracket/disk reader and 2D sketch importer (no `license.workspace = true`)
- `foundation/crates/engine/src/cmd/strike_part.rs` — `strikelegacyinfo` and `strikeimportsketch` engine commands
- `foundation/crates/ui-egui/src/menus.rs` — dedicated `.cadstrike` sketch picker, unsaved dirty flag, and CADStrike menu labels
- `foundation/crates/ui-egui/src/dialogs.rs` — About CADStrike dialog with approved transparent `../assets/branding/CADStrike.png` and MPL-2.0 `acadrust` notice
- `foundation/crates/ui-egui/src/os_window.rs` — `APP_ID = "local.cadstrike"` and `CADStrike` display name
- `foundation/crates/engine/src/settings_dir.rs` — `%APPDATA%\CADStrike` (Windows), `~/Library/Application Support/CADStrike` (macOS), `~/.config/cadstrike` (Linux/BSD)
- `foundation/apps/cadcraft/Cargo.toml` — renamed package/binary to `cadstrike` (no `license.workspace = true`)
- `foundation/apps/cadcraft/build.rs` — apostrophe-safe Windows resource embedding of `../../../assets/branding/CADStrike.ico` with `CADCRAFT_REQUIRE_WINRES` support
- `foundation/apps/cadcraft/src/main.rs` — approved `CADStrike-128.rgba` window icon, `CADStrike` version string, `CADSTRIKE_CONFIG_DIR` override support, disabled upstream self-updater and agent switch
- `foundation/apps/cadcraft/src/logging.rs` — `cadstrike.log` log rotation and filter
- `foundation/apps/cadcraft/src/profile_root.rs` — `local.cadstrike` package IDs and `CADSTRIKE_CONFIG_DIR` fence
- `foundation/assets/strike_icon.rs` — retained original generated icon source (not active runtime icon)
- `foundation/xtask/src/layers.rs` — layering entries for `cadstrike-project` and `cadstrike`

## Upstream fixes confirmed already present in v0.22.1

- Surveyor bearing range validation (`0..=90` degrees) in `crates/engine/src/units.rs`
- Checked grid index spans (`grid_index_ranges`) in `crates/ui-egui/src/canvas/grid.rs`
- Bounded control server & HTTP rejection in `apps/cadcraft/src/control_server.rs`
- Unitless DXF import (`$INSUNITS = 0` before header read) in `crates/io/src/dxf_read.rs`
