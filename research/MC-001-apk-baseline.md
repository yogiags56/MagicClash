# MC-001 — APK baseline and asset inventory

## Source identity

| Field | Observed value |
|---|---|
| Uploaded filename | `clash-of-clans-5-2.apk` |
| File size | 48,225,244 bytes |
| SHA-256 | `ad07d11c127fb082596538565473173554f760f34fef686d2b13dbf18cd37178` |
| ZIP integrity test | Passed (`ZipFile.testzip()` returned no corrupt entry) |
| Archive entries | 446 |
| CSV asset entries | 31 |
| SC asset entries | 20 |

The APK is the exact source artifact supplied in this conversation. The filename suggests a 5.2-labelled build, but the exact internal application version has **not** yet been independently verified from the binary Android manifest/resources.

## Confirmed asset groups

### Data tables — `assets/csv/`

`achievements.csv`, `alliance_badges.csv`, `alliance_portal.csv`, `animations.csv`, `billing_packages.csv`, `building_classes.csv`, `buildings.csv`, `characters.csv`, `credits.csv`, `decos.csv`, `effects.csv`, `experience_levels.csv`, `faq.csv`, `globals.csv`, `heroes.csv`, `hints.csv`, `leagues.csv`, `locales.csv`, `missions.csv`, `news.csv`, `npcs.csv`, `obstacles.csv`, `particle_emitters.csv`, `projectiles.csv`, `resource_packs.csv`, `resources.csv`, `shields.csv`, `spells.csv`, `texts.csv`, `townhall_levels.csv`, `traps.csv`

### Sprite/shape containers — `assets/sc/`

`background_npc.sc`, `background_npc_lowres.sc`, `background_player.sc`, `background_player_lowres.sc`, `buildings.sc`, `buildings_lowres.sc`, `characters.sc`, `characters_lowres.sc`, `clouds.sc`, `clouds_lowres.sc`, `debug.sc`, `env.sc`, `loading.sc`, `matchsearch.sc`, `matchsearch_lowres.sc`, `news.sc`, `overlay.sc`, `shop.sc`, `ui.sc`, `ui_lowres.sc`

The archive contains standard and `lowres` variants for several large groups, including buildings, characters, UI, and backgrounds. This is evidence for a future resolution/performance strategy; the internal object and animation schema is not yet understood.

### Other observed groups

- `assets/font/` — game fonts and debug font resources.
- `assets/music/` — music and voice/audio tracks.
- `assets/sfx/ogg/` — sound effects.
- `assets/image/` — a PNG tileset.
- `lib/armeabi-v7a/` — native library resources.
- `classes.dex`, `resources.arsc`, and `AndroidManifest.xml` — Android application metadata/runtime components.

## Format observations

- The ZIP archive is valid and contains 446 entries.
- All 31 `assets/csv/*.csv` files begin with a 9-byte legacy Supercell/LZMA1 header followed by a raw LZMA1 stream.
- For these CSV files, the observed header is: properties byte `0x5D`; 4-byte little-endian dictionary size `0x00040000`; 4-byte little-endian decoded size; raw LZMA1 data beginning at offset `0x09`.
- The CSV decoder successfully decoded all 31 files (1,057,361 output bytes total), and all decoded data passed UTF-8 validation.
- Sampled `.sc` files also begin with `0x5D` and a similar-looking header, but a CSV-style exact-size decode did not validate. Do not assume the CSV container rules apply to `.sc` files.
- The native library exposes symbols for `ResourceManager`, `DataLoaderFactory`, `CSVTable`, `LogicDataTable`, and resource loading. This corroborates a native table/resource-loading pipeline.
- Native strings include RC4-related networking symbols; this does not establish that local asset files use RC4.
- AES-related strings were found in the DEX; their presence alone does not establish that asset containers use AES.

## Current conclusions

1. We have a stable, hash-identified APK baseline.
2. The 31 CSV data tables are now decoded and their schema dimensions are recorded.
3. The proprietary `.sc` visual container format remains unresolved.
4. No `.sc` assets have yet been decoded, rendered, or converted.
5. No J2ME game code or playable build has been produced yet.

## Next tasks (MC-003)

1. Decode the binary Android manifest and resource metadata to verify package name and internal version.
2. Trace native `ResourceManager`, `DataLoaderFactory`, and `CSVTable` code paths to corroborate table and asset loading.
3. Analyze `.sc` containers independently, including their decoded size semantics and texture references.
4. Decode one small, low-risk visual sample and compare it against the original app before scaling extraction to large atlases.
5. Record every decoder assumption, test vector, expected output length, and failure case.

## Reproducibility

Run the metadata inventory script:

```sh
python3 tools/apk_inventory.py /path/to/clash-of-clans-5-2.apk -o research/apk-inventory.json
```

Run the CSV decoder tests:

```sh
python3 -m unittest discover -s tests -v
```

The decoder uses only the Python standard library and writes decoded payloads only to the output path selected by the user. Do not commit decoded proprietary asset payloads.
