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

These filenames indicate candidate tables for buildings, characters, animations, heroes, spells, resources, progression, effects, and text. Their contents are not yet decoded, so no field names, row counts, or game-balance values are asserted here.

### Sprite/shape containers — `assets/sc/`

`background_npc.sc`, `background_npc_lowres.sc`, `background_player.sc`, `background_player_lowres.sc`, `buildings.sc`, `buildings_lowres.sc`, `characters.sc`, `characters_lowres.sc`, `clouds.sc`, `clouds_lowres.sc`, `debug.sc`, `env.sc`, `loading.sc`, `matchsearch.sc`, `matchsearch_lowres.sc`, `news.sc`, `overlay.sc`, `shop.sc`, `ui.sc`, `ui_lowres.sc`

The archive contains standard and `lowres` variants for several large groups, including buildings, characters, UI, and backgrounds. This is useful evidence for a future resolution/performance strategy, but the exact internal object and animation schema remains unknown.

### Other observed groups

- `assets/font/` — game fonts and debug font resources.
- `assets/music/` — music and voice/audio tracks.
- `assets/sfx/ogg/` — sound effects.
- `assets/image/` — a PNG tileset.
- `lib/armeabi-v7a/` — two native libraries.
- `classes.dex`, `resources.arsc`, and `AndroidManifest.xml` — Android application metadata/runtime components.

## Format observations

- The ZIP archive is valid and contains 446 entries.
- The CSV and `.sc` payloads do not begin with ordinary plaintext CSV or a standard PNG/JPEG image signature.
- Sampled CSV and `.sc` files share an initial byte pattern beginning `5d 00 00 04 00`, followed by differing fields and payload bytes.
- `assets/sc/` files are large binary containers; examples include `buildings.sc` (~10.08 MB) and `characters.sc` (~7.43 MB).
- A trial raw-LZMA decode of sampled files did not succeed. This is only a negative test for the tested header assumptions, not proof that LZMA is absent elsewhere in the format.
- The native library exposes symbols associated with CSV table loading and game resource management. The inspected native strings also include RC4-related networking symbols; these do not establish that asset files use RC4.
- AES-related strings were found in the DEX, but their presence alone does not establish that the game asset containers use AES.

## Current conclusions

1. We have a stable, hash-identified APK baseline.
2. The source has a structured asset/data layout suitable for a staged extraction and conversion investigation.
3. The proprietary container/encoding format is still unresolved.
4. No assets have been decoded, rendered, or converted in this milestone.
5. No J2ME game code or playable build has been produced yet.

## Next tasks (MC-002)

1. Decode the binary Android manifest and resource metadata to verify package name and internal version.
2. Inspect DEX string/method references around resource loading and identify Java-side data wrappers.
3. Inspect native resource-loader symbols and narrow down the `.sc` and CSV container format.
4. Create minimal test fixtures from metadata and build a decoder with strict size/checksum validation once the format is proven.
5. Render one small, low-risk source sample first; compare output against the original app before scaling extraction to all assets.
6. Record every decoder assumption, test vector, expected output length, and failure case.

## Reproducibility

Run the metadata inventory script:

```sh
python3 tools/apk_inventory.py /path/to/clash-of-clans-5-2.apk -o research/apk-inventory.json
```

The script uses only the Python standard library and records metadata/hashes for CSV and `.sc` entries. It does not extract or alter proprietary payloads.
