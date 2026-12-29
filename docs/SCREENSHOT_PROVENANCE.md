# CADStrike screenshot provenance

The published website (`docs/index.html`) and repository `README.md` use three uncomposited 1600 × 1000 captures copied verbatim from the pinned Rust CADCraft foundation workspace under `foundation/docs/images/`:

| Published asset | Foundation source | Dimensions | SHA-256 |
| --- | --- | --- | --- |
| `docs/assets/cadstrike-workspace.png` | `foundation/docs/images/ui-apartment.png` | 1600 × 1000 | `F69C3CCCB7E7FF5210163E732D06F7AF511F0026F1227C16E9B01DA902D3E4D9` |
| `docs/assets/cadstrike-bracket.png` | `foundation/docs/images/ui-bracket.png` | 1600 × 1000 | `F4E11A680317F30170A1D384C0A91E63BA4A970F1DC92C2CAA0D643050B64157` |
| `docs/assets/cadstrike-layout.png` | `foundation/docs/images/ui-layout.png` | 1600 × 1000 | `5AD14EC8B9C119F17E6CA3480C140684EA498647140452E0C6F1B8955422E989` |

## Scope notes

- `cadstrike-workspace.png` shows `apartment.dxf` in model space: hatched walls, TrueType `MTEXT` room labels, a `TABLE` room schedule, multileader callout, architectural dimensions, Layers/Properties inspectors, and command line.
- `cadstrike-bracket.png` shows `Bracket.dwg` in model space: mechanical front view with bolt-hole centerlines, dimensions, `ANSI31`-hatched Section A-A, engineering notes, and title block.
- `cadstrike-layout.png` shows the `A1 Plan` paper-space layout tab (`PAPER` mode) with a printable sheet border and scaled viewport ready for `PLOT` / `EXPORTPDF`.
- All three captures originate from the pinned `storytold/cadcraft` `v0.22.1` foundation source (`foundation/docs/images/`). Earlier legacy root-editor captures are retired from public documentation; see `docs/SOURCE_BUILD_PROVENANCE.md` for native Windows build and smoke-test records.
