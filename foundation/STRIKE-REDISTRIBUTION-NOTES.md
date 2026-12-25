# CADStrike source migration redistribution notes

The donor `LICENSE-MIT`, `LICENSE-APACHE`, `NOTICE`, and `ATTRIBUTION.md` remain intact in this nested workspace. Upstream `storytold/cadcraft` CI (`.github/`), agent rules (`AGENTS.md`, `CLAUDE.md`, `.mcp.json`), ArtCraft brand marks (`docs/brand/`), and CADCraft app icons (`assets/app-icon/`) are removed from this repository.

The About panel embeds `../assets/branding/CADStrike.png` from the parent CADStrike repository. Its approved transparent original logo and provenance remain under `../assets/branding/`; that artwork is not covered by the donor MIT/Apache grant. Keep the asset and its provenance together when building or packaging this nested workspace.

The `Cargo.lock` resolves DWG support through `craft-dwg` (pinned to `storytold/craft-libs`), which depends on `acadrust` under MPL-2.0. Treat native CADStrike builds as including that separate library. Before distribution, include its MPL-2.0 notice and a way to obtain its corresponding unmodified source at the exact version; identify any local modifications to MPL files and make those files available under MPL-2.0 if modifications are ever made. CADStrike does not modify `acadrust`.

Preserve donor attribution and assemble a complete resolved dependency and asset notice bundle before shipping any release installer or portable ZIP.
