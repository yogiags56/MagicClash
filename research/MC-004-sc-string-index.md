# MC-004 — SC string index and CSV-to-asset cross-reference

## Scope and method

This stage extends MC-003 with a reproducible index of candidate resource identifiers inside the supplied APK's compressed `.sc` containers.

The tool:
1. Reads the 9-byte outer header.
2. Decompresses the raw LZMA1 stream with the observed parameters.
3. Scans for ASCII identifier candidates.
4. Retains a candidate only when the byte immediately before the identifier equals its ASCII byte length.
5. Reports offsets, names, occurrence counts, unique-name counts, and the observed decompressed-size delta.

This is a **heuristic string index**, not a complete SC parser. A matching prefix strongly suggests a length-prefixed string, but does not alone prove the surrounding record schema or the semantic role of every string.

## APK baseline

- Source APK: `clash-of-clans-5-2.apk`
- SHA-256: `ad07d11c127fb082596538565473173554f760f34fef686d2b13dbf18cd37178`
- SC containers scanned: 20 of 20
- Total candidate occurrences: 10,665

## Results by container

| Container | Candidate occurrences | Unique candidate names | Output-size delta |
|---|---:|---:|---:|
| `background_npc.sc` | 60 | 60 | +1 |
| `background_npc_lowres.sc` | 18 | 18 | +1 |
| `background_player.sc` | 1 | 1 | 0 |
| `background_player_lowres.sc` | 2 | 2 | 0 |
| `buildings.sc` | 1,275 | 854 | +1 |
| `buildings_lowres.sc` | 1,251 | 834 | +1 |
| `characters.sc` | 870 | 847 | +1 |
| `characters_lowres.sc` | 635 | 617 | 0 |
| `clouds.sc` | 2 | 2 | +1 |
| `clouds_lowres.sc` | 2 | 2 | +1 |
| `debug.sc` | 19 | 11 | +1 |
| `env.sc` | 3 | 3 | 0 |
| `loading.sc` | 26 | 16 | 0 |
| `matchsearch.sc` | 6 | 6 | +1 |
| `matchsearch_lowres.sc` | 6 | 6 | 0 |
| `news.sc` | 2 | 2 | 0 |
| `overlay.sc` | 4 | 4 | +1 |
| `shop.sc` | 208 | 91 | +1 |
| `ui.sc` | 3,152 | 1,462 | +1 |
| `ui_lowres.sc` | 3,123 | 1,436 | 0 |

The repeated +1 output discrepancy remains unresolved. The indexer preserves the measured output and does not trim it to the header's size-like field.

## Identified original game resource names

### Character animation identifiers

Examples from `characters.sc`:

- `archer1_attack1_1`, `archer1_attack1_2`, `archer1_attack1_3`
- `archer1_idle1_1`, `archer1_idle1_2`, `archer1_idle1_3`
- `archer1_run1_1`, `archer1_run1_2`, `archer1_run1_3`
- `archerQueen_lvl1_idle1_1`
- `archerQueen_lvl1_attack1_1`

These names indicate that the character resource group contains multiple animation/action frame identifiers and level-specific hero resources. The string index does not establish frame timing, pivot points, texture rectangles, or animation playback order.

### Building identifiers

Examples from `buildings.sc`:

- `laboratory_lvl1` through level-specific laboratory identifiers
- `alliance_castle_lvl1`
- `darkBarracks_lvl1`
- `barracks_lvl1`
- `heroaltar_archer_queen_lvl1`
- `heroaltar_barbarian_king_lvl1`
- `basic_cannon_lvl1_base`

The resource group also includes construction, upgrade, damaged, and base-related naming patterns. Their exact record semantics remain to be parsed.

### UI and shop identifiers

Examples from `ui.sc`:

- `player_profile`
- `alliance_create`
- `alliance_invite`
- `leaderboards`

Examples from `shop.sc`:

- `icon_gold_big`
- `icon_elixir_big`
- `icon_dark_elixir_big`
- `icon_gem_huge`
- `shop_category`

The original UI group includes online-oriented screens. MagicClash should retain recognizable offline-relevant presentation while omitting online Clan/multiplayer flows as required by the project design.

## Cross-reference with decoded CSV tables

The source APK's decoded `characters.csv` has 82 parsed rows and 56 columns. Its header includes `Name`, `TID`, `SWF`, `IconSWF`, `IconExportName`, `Projectile`, and `Animation`. The Barbarian row identifies its resource group as `sc/characters.sc`.

The decoded `buildings.csv` has 186 parsed rows and 89 columns. Its header includes `Name`, `BuildingClass`, `SWF`, `ExportName`, `ExportNameNpc`, and `ExportNameConstruction`. The Troop Housing row references `sc/buildings.sc` and the export name `fireplace_lvl1`.

This cross-reference is important: CSV rows provide gameplay/data definitions and point to SC resource groups/export names. It gives the future asset pipeline a grounded way to map logical game entities to named visual resources. It does not yet prove that all CSV export names map one-to-one to the candidate strings indexed here.

## Tooling and tests

- `tools/supercell_sc_strings.py` — bounded SC decompression and candidate string indexer. Supports one file or a directory, JSON output, and a configurable minimum string length.
- `tests/test_supercell_sc_strings.py` — tests for length-prefixed strings, invalid/unprefixed strings, configurable minimum length, non-ASCII data, and short headers.

Run the unit suite:

```sh
python3 -m unittest discover -s tests -v
```

Run the indexer:

```sh
python3 tools/supercell_sc_strings.py /path/to/assets/sc
```

Export a metadata index:

```sh
python3 tools/supercell_sc_strings.py /path/to/assets/sc --json > sc-string-index.json
```

The JSON output contains metadata and candidate identifiers only; it does not include decoded proprietary binary payloads or extracted images.

## Conclusions

1. The candidate length-prefixed ASCII string pattern occurs across all 20 SC containers.
2. The largest identifier groups are `ui.sc`, `ui_lowres.sc`, `buildings.sc`, `buildings_lowres.sc`, and `characters.sc`.
3. Character, building, and shop identifiers are recognizable and consistent with the source CSV table references.
4. Standard/low-resolution groups contain many overlapping resource names, supporting a shared logical resource naming scheme across variants.
5. No full SC object parser, texture decoder, sprite exporter, or animation renderer exists yet.

## Next milestone — MC-005

1. Trace the binary records around the string table and identify offsets/counts.
2. Compare standard and low-resolution container structures and their matching names.
3. Correlate selected CSV export names with exact SC identifiers.
4. Identify the texture/image payload format and atlas mapping.
5. Parse and reconstruct one small, verifiable visual object end-to-end.
6. Keep the first rendering test limited to one source asset; do not claim visual reconstruction until compared against the original source.
