# CADStrike Redistribution & Brand Compliance Notes

CADStrike is a first-party ProWebDevSolutions (PWDS) Strike Suite desktop CAD application built on upstream [`tangency-labs/solidcraft`](https://github.com/tangency-labs/solidcraft) `v0.76.0` (commit `3aa20ac35a1bfc89460ce4aa8a596d3f2159d798`).

## Upstream Open-Source Attribution Preserved

All upstream open-source code and open-licensed assets retain their original licences (`MIT OR Apache-2.0`, `SIL OFL 1.1`, `CC0-1.0`, `ODC-By-1.0`, `CC-BY 4.0`, `Ubuntu Font Licence 1.0`, `Public Domain`), and the upstream notice files remain intact at the repository root:

- [`LICENSE-MIT`](LICENSE-MIT)
- [`LICENSE-APACHE`](LICENSE-APACHE)
- [`NOTICE`](NOTICE)
- [`ATTRIBUTION.md`](ATTRIBUTION.md)
- [`THIRD-PARTY-LICENSES.txt`](THIRD-PARTY-LICENSES.txt)

## Strict `LICENSE-BRAND` Removal & Replacement

Upstream `LICENSE-BRAND` (`LicenseRef-SolidCraft-Brand`) restricts redistribution of SolidCraft's name, logos, app icons, document icons, and brand-licensed UI SVG icon masters under a fork name. Every `LICENSE-BRAND` and third-party trademark asset present in `v0.76.0` has been removed or replaced before distribution:

1. **Removed upstream brand kits & app/document icons:**
   - `assets/branding/` (SolidCraft marks, wordmarks, lockups, `og.png`) — removed and replaced with approved first-party PWDS CADStrike branding (`assets/branding/CADStrike.png`, `CADStrike.ico`, `CADStrike-128.rgba`, `PWDS-logo.png`, `PWDS-logo-orange.svg`, `provenance.json`).
   - `assets/icons/app/` (SolidCraft Windows/macOS/Linux app icons & ICO encoder) — removed completely.
   - `assets/icons/documents/` (SolidCraft document icons under `LICENSE-BRAND`) — removed completely.
   - `assets/archive/icons/` (archived SolidCraft macOS VectorCraft icon master) and `assets/platforms/macos/dmg/background.tiff` (upstream SolidCraft DMG installer artwork) — removed completely.
   - `docs/sponsors/blacksmith-ci-powered.png` and `solidcore/docs/sponsors/blacksmith-ci-powered.png` (third-party sponsor mark) — removed completely.
   - `docs/screenshots/`, `docs/book/src/media/`, and upstream UI mockup PNGs in `docs/design/{ux-redesign,drawing-ui}/` — removed from GitHub Pages root and replaced by clean-room CADStrike runtime captures in `docs/assets/`.
2. **Replaced Rust brand mark modules with clean-room CADStrike code:**
   - `crates/viewport/src/app_icon.rs` — replaced completely with a clean-room CADStrike icon renderer backed by `assets/branding/CADStrike-128.rgba`.
   - `crates/look/src/glyphs.rs` (`brand_mark` / `brand_mark_styled`) — replaced with a clean-room CADStrike geometric emblem.
   - `apps/solidcraft/src/space_mouse/lcd.rs` — replaced SolidCraft mark SVG with a clean-room inline CADStrike geometric SVG mark.
3. **Replaced `LICENSE-BRAND` & third-party trademark UI SVG masters in `crates/look/icons/design/svg/`:**
   - The 60 SVG masters explicitly licensed `MIT OR Apache-2.0` in upstream `ATTRIBUTION.md` are retained intact.
   - All 576 `LICENSE-BRAND` SVG masters, `flat/discord.svg`, `flat/kofi.svg`, plus `flat/sort_by.svg` and `model/living_hinge.svg` (580 files total) were removed and replaced with freshly authored, clean-room geometric CADStrike SVG icon masters under `MIT OR Apache-2.0` using the open-source semantic role hexes from `crates/color/inputs/palette.toml`.
4. **Disabled upstream SolidCraft telemetry, auto-updater, and sponsor links:**
   - Windows release builds compile with `--no-default-features --features raytrace-cpu,bundled-render-library,profile,mesh-convert,cadir,solidcore` (omitting `usage-stats`).
   - Runtime settings and data are isolated to `%APPDATA%\CADStrike` (or `<exe_dir>\CADStrikeData` when `portable.txt` is present).
   - Upstream SolidCraft GitHub auto-update checks and Ko-fi/Discord titlebar pills are disabled at runtime in CADStrike.

## First-Party PWDS Strike Brand Assets

The approved PWDS CADStrike brand artwork under `assets/branding/` (`CADStrike.png`, `CADStrike.ico`, `CADStrike-128.rgba`, `PWDS-logo.png`, `PWDS-logo-orange.svg`) and `assets/branding/provenance.json` are first-party PWDS assets verified by `scripts/check_approved_branding.py` and are separate from the upstream `MIT OR Apache-2.0` code grant.
