<p align="center">
  <img src="assets/branding/CADStrike.png" alt="CADStrike" width="128" height="128">
</p>

<h1 align="center">CADStrike</h1>

<p align="center">
  <strong>Pure-Rust 3D Parametric CAD &amp; 2D Technical Drafting for Windows</strong><br>
  Powered by the <code>SolidCore</code> B-Rep kernel and <a href="https://github.com/tangency-labs/solidcraft"><code>tangency-labs/solidcraft</code></a> <code>v0.76.0</code> (<code>MIT OR Apache-2.0</code>).
</p>

<p align="center">
  <a href="https://gerbzz.github.io/CADStrike/"><strong>Live Showcase Site</strong></a> &nbsp;&middot;&nbsp;
  <a href="https://github.com/Gerbzz/CADStrike/releases/latest"><strong>Windows x64 Portable Release</strong></a> &nbsp;&middot;&nbsp;
  <a href="STRIKE-REDISTRIBUTION-NOTES.md"><strong>Brand &amp; License Compliance</strong></a>
</p>

<p align="center">
  <img src="docs/assets/cadstrike-modeling.png" alt="CADStrike 3D parametric modeling workspace with multi-track 2D history timeline" width="960">
</p>

<p align="center">
  <img src="docs/assets/cadstrike-overview.svg" alt="Three core workflows in CADStrike: 3D B-Rep Solids, Sheet Metal & Joints, and 2D Drawings & STEP" width="960">
</p>

## Highlights

- **Exact Pure-Rust B-Rep Modeling (`SolidCore`)**: Sketch-driven extrude, revolve, sweep, loft, hole, fillet, chamfer, shell, draft, ribs, bosses, Booleans, and parametric configuration tables with full multi-track 2D feature history and rollback.
- **Sheet Metal &amp; Weldments**: Base flanges, edge bends, hems, miters, relief cuts, K-factor flat pattern unfolding, structural frame profiles, and weld beads.
- **Assemblies &amp; Motion Joints**: Multi-component hierarchies, linked external designs, rigid/revolute/slider/cylindrical/planar/ball joints, interference checks, and associative motion traces.
- **Class-A NURBS Surfacing**: Boundary patches, G1/G2 blends, ruled/offset/trim/stitch surfaces, zebra stripe analysis, curvature combs, and deviation inspection.
- **Associative 2D Technical Drawings**: Projected orthographic, section, detail, and broken views, associative dimensions, GD&amp;T callouts, balloons, BOM tables, and vector PDF / DXF sheet exports.
- **CAD &amp; Mesh Interchange**: Native **STEP (AP214/AP242)**, **IGES**, **DXF**, **KiCad PCB**, **STL**, **3MF**, **OBJ**, and **glTF/GLB**, plus CPU ray-traced studio rendering (`raytrace-cpu` + `bundled-render-library`).
- **Headless CLI &amp; MCP Automation**: Built-in CLI mode (`--cli`) and JSON-RPC 2.0 MCP server for scripted modeling, geometry inspection, batch conversion, and deterministic visual verification.
- **Clean Strike Suite Ownership**: Zero Electron/WebView overhead, static MSVC CRT, telemetry compiled out (`usage-stats` omitted), upstream SolidCraft auto-updater and sponsor links disabled, isolated settings in `%APPDATA%\CADStrike` or portable `CADStrikeData` (when `portable.txt` sits beside `cadstrike.exe`).

## Workspace Layout

| Path | Role |
|---|---|
| [`apps/solidcraft`](apps/solidcraft) | Primary desktop binary (`cadstrike.exe`, `[[bin]] name = "cadstrike"`), Windows `.res` icon &amp; `VERSIONINFO` embedding, portable mode (`CADStrikeData`), and wgpu/egui host shell. |
| [`solidcore/`](solidcore) | Vendored pure-Rust exact B-Rep solid modeling kernel (`solidcore-ops`, `solidcore-step`, `cad-geom`, `cad-mesh`). |
| [`crates/engine`](crates/engine) &amp; [`crates/doc`](crates/doc) | Parametric feature engine, document model, command registry, crash recovery, and plugin sandbox. |
| [`crates/sketch`](crates/sketch) &amp; [`crates/feature-*`](crates) | 2D/3D parametric sketch constraint solver plus feature crates for sheet metal, drawings, holes, frames, welds, forms, routing, and CAM. |
| [`crates/io`](crates/io) &amp; [`crates/mcp`](crates/mcp) | STEP/IGES/DXF/STL/3MF/OBJ/glTF/KiCad I/O and local JSON-RPC 2.0 MCP automation server. |
| [`crates/ui-egui`](crates/ui-egui), [`crates/look`](crates/look) &amp; [`crates/viewport`](crates/viewport) | Native `egui`/`wgpu` CAD interface, clean-room MIT/Apache-2.0 geometric icon masters, and CADStrike application mark renderer. |
| [`assets/branding/`](assets/branding) | Approved first-party PWDS CADStrike brand artwork (`CADStrike.png`, `CADStrike.ico`, `CADStrike-128.rgba`) and `provenance.json`. |
| [`docs/`](docs) | CADStrike GitHub Pages showcase site ([`gerbzz.github.io/CADStrike`](https://gerbzz.github.io/CADStrike/)). |

## Build &amp; Verify on Windows

Install Rust `1.99.1` (matching [`rust-toolchain.toml`](rust-toolchain.toml)) with the `x86_64-pc-windows-msvc` target, then run from the repository root:

```powershell
# 1. Verify approved PWDS branding & LICENSE-BRAND hygiene
python scripts/check_approved_branding.py

# 2. Verify workspace metadata and rebranded crate tests
cargo metadata --no-deps --format-version 1 | Out-Null
cargo test --locked --package solidcraft-viewport --lib app_icon
cargo test --locked --package solidcraft-look
cargo test --locked --package solidcraft --test windows_resources `
  --no-default-features `
  --features raytrace-cpu,bundled-render-library,profile,mesh-convert,cadir,solidcore

# 3. Build portable Windows x64 release binary (no telemetry / usage-stats)
$env:CARGO_TARGET_X86_64_PC_WINDOWS_MSVC_RUSTFLAGS = "-C target-feature=+crt-static"
cargo build --release --locked `
  --package solidcraft `
  --bin cadstrike `
  --no-default-features `
  --features raytrace-cpu,bundled-render-library,profile,mesh-convert,cadir,solidcore `
  --target x86_64-pc-windows-msvc
```

The release executable is emitted at `target\x86_64-pc-windows-msvc\release\cadstrike.exe` with embedded `CADStrike.ico`, `ProductName = "CADStrike"`, and `OriginalFilename = "cadstrike.exe"`.

## Releases, Attribution &amp; Licensing

- **Automated Windows CI &amp; Signing**: [`.github/workflows/release-windows.yml`](.github/workflows/release-windows.yml) builds and verifies `cadstrike.exe`, checks PE x64 GUI headers and `VERSIONINFO`, supports Azure Artifact Signing with Authenticode verification, and packages `CADStrike-windows-x64.zip`, `CADStrike-windows-x64.zip.sha256`, and `build-manifest.json`.
- **Upstream Open-Source Attribution**: CADStrike is powered by [`tangency-labs/solidcraft`](https://github.com/tangency-labs/solidcraft) `v0.76.0` (commit `3aa20ac35a1bfc89460ce4aa8a596d3f2159d798`) under **`MIT OR Apache-2.0`**. Upstream [`LICENSE-MIT`](LICENSE-MIT), [`LICENSE-APACHE`](LICENSE-APACHE), [`NOTICE`](NOTICE), [`ATTRIBUTION.md`](ATTRIBUTION.md), and [`THIRD-PARTY-LICENSES.txt`](THIRD-PARTY-LICENSES.txt) are preserved intact.
- **Strict `LICENSE-BRAND` Compliance**: All upstream `LICENSE-BRAND` (`LicenseRef-SolidCraft-Brand`) artwork — including SolidCraft logos, app icons, document icons, Rust mark geometry, and brand-licensed UI SVG icon masters — has been removed and replaced with first-party PWDS CADStrike branding and clean-room `MIT OR Apache-2.0` geometric SVG icons. See [`STRIKE-REDISTRIBUTION-NOTES.md`](STRIKE-REDISTRIBUTION-NOTES.md) for the complete compliance ledger.
- **First-Party PWDS Artwork**: Approved CADStrike brand assets in [`assets/branding/`](assets/branding) (with the [PWDS mark](assets/branding/PWDS-logo-orange.svg)) are separate from the upstream open-source code grant.
