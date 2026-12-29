<p align="center">
  <a href="https://gerbzz.github.io/CADStrike/"><strong>CADStrike website</strong></a>
  &nbsp; · &nbsp; <a href="https://github.com/Gerbzz/CADStrike/releases/latest">Windows download</a>
  &nbsp; · &nbsp; <a href="https://gerbzz.github.io/CADStrike/#ch-timeline">Gallery</a>
</p>

<p align="center">
  <img src="assets/branding/CADStrike.png" alt="Approved CADStrike logo" width="132" height="132" />
</p>

<h1 align="center">CADStrike</h1>

<p align="center">
  <a href="https://prowebdevsolutions.com"><picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/branding/PWDS-logo-orange.svg">
    <img src="assets/branding/PWDS-logo.png" alt="PWDS company logo" width="112">
  </picture></a>
</p>

<p align="center">
  <strong>Give an idea its dimensions.</strong> Native Rust 2D technical drafting with command-line precision, object snaps, geometric constraints, DXF/DWG interoperability, and paper-space PDF plotting.
</p>

<p align="center">
  Native Rust (eframe / egui / wgpu) &nbsp; · &nbsp; Windows x64 &nbsp; · &nbsp; <a href="foundation/LICENSE-MIT">MIT / Apache-2.0 foundation</a> &nbsp; · &nbsp; <a href="https://github.com/Gerbzz/CADStrike/actions/workflows/release-windows.yml">Windows builds</a> &nbsp; · &nbsp; <a href="PROJECT.md">Architecture &amp; signing</a>
</p>

<p align="center">
  <a href="https://gerbzz.github.io/CADStrike/"><img src="docs/assets/cadstrike-workspace.png" width="100%" alt="CADStrike 2D drafting desktop displaying an apartment floor plan in apartment.dxf with hatched walls, room schedule table, multileader note, architectural dimensions, Layers and Properties panels, and bottom command line" /></a>
</p>

## Quick start

<p align="center">
  <img src="docs/assets/cadstrike-overview.svg" alt="Draft and snap with geometric constraints, open and save DXF and DWG drawings, and plot paper-space layouts to PDF." width="100%" />
</p>

1. Download the [latest Windows portable ZIP](https://github.com/Gerbzz/CADStrike/releases/latest) (`CADStrike-windows-x64.zip`), extract it, and run `cadstrike.exe`.
2. Try typing directly at the command line: `line 0,0 @120,0 @0,80 c`, `circle 60,40 15`, then `zoom e`. Object snaps, polar tracking, ortho, grips, and right-click-to-repeat work out of the box.
3. Open existing **DXF** (R12–2018) or **DWG** (R13–2018 via `acadrust`) drawings, or import an older `.cadstrike` v1 bracket/disk project via **File → Import CADStrike sketch** without modifying the original file.
4. Keep `portable.txt` beside `cadstrike.exe` to store settings, autosaves, and rotated logs inside `CADStrikeData` with no external updaters or background accounts.

> Verify your release download in PowerShell with `Get-FileHash .\CADStrike-windows-x64.zip -Algorithm SHA256` and compare against `archive_sha256` in `build-manifest.json` from the same GitHub Release.

## Real workspace views

<table>
  <tr>
    <td width="50%" valign="top">
      <a href="docs/assets/cadstrike-bracket.png"><img src="docs/assets/cadstrike-bracket.png" width="100%" alt="Mechanical mounting bracket drawing in Bracket.dwg with bolt-hole centerlines, dimensions, ANSI31 hatched Section A-A, material notes, and title block" /></a>
      <br/><strong>Mechanical DWG &amp; constraints</strong><br/>
      Two-view part drafting with centerlines, ANSI31 section hatching, associative dimensions, damped Gauss-Newton geometric constraints, and native DWG/DXF read-write.
    </td>
    <td width="50%" valign="top">
      <a href="docs/assets/cadstrike-layout.png"><img src="docs/assets/cadstrike-layout.png" width="100%" alt="Paper-space A1 Plan layout sheet showing a white printable sheet with scaled viewport, Layers and Properties inspectors, and PAPER status bar indicator" /></a>
      <br/><strong>Paper-space layouts &amp; PDF plotting</strong><br/>
      Compose scaled viewports on A1 or custom sheets, double-click into model space through a viewport, configure per-viewport layer freeze, and export crisp vector PDF, SVG, or PNG.
    </td>
  </tr>
</table>

<p align="center">
  <a href="https://gerbzz.github.io/CADStrike/#ch-timeline">Explore the interactive gallery and module index on the CADStrike website</a>
</p>

## Development

<details>
<summary><strong>Workspace guide</strong> · Nested CADCraft foundation desktop and retained legacy part workflow</summary>

This repository intentionally maintains two separate Cargo workspaces (see [PROJECT.md](PROJECT.md) and [docs/CADCRAFT_FOUNDATION.md](docs/CADCRAFT_FOUNDATION.md)):

| Workspace / Package | What it does |
| --- | --- |
| [`foundation/apps/cadcraft`](foundation/apps/cadcraft) (`cadstrike`) | Primary local 2D drafting desktop (`eframe` / `egui` / `wgpu`), isolated `%APPDATA%\CADStrike` and portable `CADStrikeData` profiles, disabled upstream updater/Discord hooks, and embedded Windows identity resources. |
| [`foundation/crates/engine`](foundation/crates/engine) (`cadcraft-engine`) | Interactive command line, prompts with `[Keywords]`, aliases, object snaps, selection, undo, and `.scr` scripts. |
| [`foundation/crates/geom`](foundation/crates/geom) & [`constraints`](foundation/crates/constraints) | Double-precision `f64` curve/offset/intersection kernel and damped Gauss-Newton geometric + dimensional constraint solver with expression parameters. |
| [`foundation/crates/doc`](foundation/crates/doc) & [`render`](foundation/crates/render) | Copy-on-write drawing database (entities, symbol tables, blocks, paper-space layouts) plus display lists and `tiny-skia` CPU rasterization. |
| [`foundation/crates/io`](foundation/crates/io) & [`fonts`](foundation/crates/fonts) | DXF (R12–2018), DWG (via `acadrust`), SVG/PDF import, vector PDF/SVG/PNG export, single-stroke drafting font, and HarfBuzz/BiDi `MTEXT` shaping. |
| [`foundation/crates/cadstrike-project`](foundation/crates/cadstrike-project) | Strict `.cadstrike` v1 reader and `strikeimportsketch` command importing legacy bracket/disk sketches into separate unsaved metric 2D drawings. |
| [`foundation/apps/cadcraft-cli`](foundation/apps/cadcraft-cli) & [`crates/mcp`](foundation/crates/mcp) | Headless CLI (`info`, `convert`, `run`, `commands`, `mcp`) and JSON-RPC 2.0 MCP server with path-confined automation roots. |
| Root [`Cargo.toml`](Cargo.toml) (`cadstrike-ui`, `cadstrike`) | Retained legacy first-party bracket/disk editor and binary STL reference export CLI. Kept separate so existing `.cadstrike` v1 projects remain readable and exportable. |

</details>

<details>
<summary><strong>Build and verify on Windows</strong> · Launcher script, manual Cargo, branding contract, and legacy CLI</summary>

Install a Rust toolchain supporting edition 2024 (Rust 1.95+) and the Windows desktop SDK (`rc.exe`) required for embedded icon/version resources. From the repository root:

```powershell
.\scripts\Start-CADStrike.ps1 -PlanOnly   # inspect workspace, binary, and Git SHA stamp; no build or launch
.\scripts\Start-CADStrike.ps1 -BuildOnly  # build foundation desktop without launching
.\scripts\Start-CADStrike.ps1             # build if needed and start CADStrike (pass -AppArguments @('--sample') for sample drawing)
```

For manual Cargo builds and branding checks, always target `foundation/Cargo.toml` explicitly:

```powershell
python scripts/check_approved_branding.py
$env:CADCRAFT_REQUIRE_WINRES = "1"
$env:CADCRAFT_BUILD_SHA = (git rev-parse --short=12 HEAD)
cargo run --locked --manifest-path foundation/Cargo.toml --package cadstrike --bin cadstrike --target-dir foundation/target
```

To use the retained legacy bracket/disk editor or CLI from the root workspace (note that root `cadstrike` is the legacy CLI, whereas `foundation/target/.../cadstrike.exe` is the primary desktop):

```powershell
cargo test --locked --offline
cargo run --locked --offline --features native-ui --bin cadstrike-ui
cargo run --locked --offline --bin cadstrike -- new-bracket 80 50 10 6 bracket.cadstrike
cargo run --locked --offline --bin cadstrike -- export-stl bracket.cadstrike bracket.stl
```

</details>

## Scope, verification, and licensing

- **Honest scope:** Published `main` centers on the pinned Rust 2D CADCraft drafting desktop in [`foundation/`](foundation/) with visible `.cadstrike` v1 sketch import. General 3D parametric B-rep solids, assemblies, STEP export, and cross-platform release acceptance remain open future work. See [docs/CADCRAFT_FOUNDATION.md](docs/CADCRAFT_FOUNDATION.md) and [docs/SOURCE_BUILD_PROVENANCE.md](docs/SOURCE_BUILD_PROVENANCE.md) for current audit evidence and boundaries.
- **Automated Windows releases & signing:** Official Windows x64 portable archives (`CADStrike-windows-x64.zip`) and `build-manifest.json` SHA-256 manifests are built on GitHub-hosted runners via [`.github/workflows/release-windows.yml`](.github/workflows/release-windows.yml), with branding checks (`scripts/check_approved_branding.py`), PE subsystem/`VERSIONINFO` verification, and Azure Artifact Signing support.
- **Upstream attribution & licenses:** The nested [`foundation/`](foundation/) workspace is based on pinned [`storytold/cadcraft`](https://github.com/storytold/cadcraft) `v0.22.1` under `MIT OR Apache-2.0` ([`foundation/LICENSE-MIT`](foundation/LICENSE-MIT), [`foundation/LICENSE-APACHE`](foundation/LICENSE-APACHE), [`foundation/NOTICE`](foundation/NOTICE), [`foundation/ATTRIBUTION.md`](foundation/ATTRIBUTION.md)). Native DWG interoperability links `acadrust` under `MPL-2.0` ([`foundation/licenses/dwg/`](foundation/licenses/dwg/)). Third-party Rust dependencies retain their upstream licenses as recorded in the corresponding `Cargo.lock` files. No separate first-party license has been selected for the retained original root checkpoint.
- **PWDS brand artwork:** Approved first-party Strike branding artwork under `assets/branding/` is separate from the donor MIT/Apache grant; see [`foundation/STRIKE-REDISTRIBUTION-NOTES.md`](foundation/STRIKE-REDISTRIBUTION-NOTES.md). The company mark in this masthead is the [official PWDS logo](https://github.com/Gerbzz/PWDS-Website/blob/main/public/prowebdevsolutions-logo.png), with the [official orange display asset](https://prowebdevsolutions.com/images/prowebdevsolutions-logo-orange.svg) for dark backgrounds.
