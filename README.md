# MagicClash

**MagicClash** is an offline J2ME adaptation project based on the user-supplied Clash of Clans APK. The goal is to preserve the original game's recognizable content and core village/battle loop while rebuilding its runtime, data pipeline, and interface for physical-keypad feature phones.

## Project rules

- Treat the supplied APK as the authoritative source for this project's reference content and version baseline.
- Preserve original Clash of Clans character, building, environment, animation, audio, and UI identity wherever the source data can be reconstructed.
- Rebuild interaction and layout for physical keypads; do not assume a touchscreen.
- Keep gameplay fully offline: local village progression, resource production, upgrades, troop training, generated enemy villages, battles, loot, defense, and local saves.
- Do not implement online multiplayer or Clan functionality.
- Do not silently replace original content with generic fantasy assets.
- Keep source code, format research, converters, tests, and reproducible build instructions in version control. Do not commit the source APK or redistribute extracted proprietary payloads in this repository.

## Source APK baseline

- Uploaded filename: `clash-of-clans-5-2.apk`
- Size: 48,225,244 bytes
- SHA-256: `ad07d11c127fb082596538565473173554f760f34fef686d2b13dbf18cd37178`
- ZIP integrity: passed
- Archive entries: 446
- `assets/csv/` entries: 31
- `assets/sc/` entries: 20
- Internal package name and app version: not yet independently verified

## Milestone status

**MC-001 — APK Baseline:** completed.

**MC-002 — Legacy CSV Decoder:** completed for all 31 `assets/csv/*.csv` files.

- [x] Confirm the 9-byte legacy header and raw LZMA1 layout.
- [x] Decode all 31 CSV tables and validate UTF-8.
- [x] Add a reproducible decoder and unit tests.
- [x] Record metadata-only table row/column counts.

**MC-003 — SC Container Reconnaissance:** initial probe completed; format analysis remains in progress.

**MC-004 — SC String Index and CSV Cross-Reference:** candidate identifier indexing completed across all 20 SC containers; full record parsing remains in progress.

- [x] Add a reproducible indexer for length-prefixed ASCII identifier candidates.
- [x] Index all 20 SC containers (10,665 candidate occurrences).
- [x] Cross-reference character and building resource groups against decoded CSV table fields.
- [x] Add unit tests for the identifier indexer.
- [ ] Parse SC record structures, texture references, and animation metadata.
- [ ] Reconstruct and visually validate one original visual asset.

- [x] Inventory all 20 `.sc` containers and identify standard/low-resolution pairs.
- [x] Confirm the common observed outer LZMA-like header parameters.
- [x] Probe decompression output for all 20 files and record the size-field discrepancy.
- [x] Record native resource/movie-clip loader symbols as corroborating evidence.
- [x] Add a bounded metadata-only SC decompression probe and regression tests.
- [ ] Verify package name and internal app version from Android metadata.
- [ ] Explain the one-byte discrepancy found in 12 of 20 SC decompression probes.
- [ ] Parse SC object records, texture references, and animation structures.
- [ ] Reconstruct and visually validate one small original asset.

See [MC-001 APK baseline](research/MC-001-apk-baseline.md), [MC-002 CSV decoder report](research/MC-002-csv-decoder.md), [MC-003 SC reconnaissance](research/MC-003-sc-container.md), and [MC-004 SC string index](research/MC-004-sc-string-index.md).

## Runtime target

Initial engineering target: **MIDP 2.0 / CLDC 1.1**, with an adaptive renderer for supported J2ME screen sizes and a keypad-first control scheme. Final device profiles and performance budgets will be documented after the rendering prototype is measured.

## Repository structure

- `research/` — source provenance, inventories, format notes, and reverse-engineering evidence.
- `tools/` — deterministic inspection and conversion utilities.
- `src/` — J2ME application and game systems (to be added after the source/data pipeline is understood).
- `tests/` — automated format, parser, simulation, and regression tests.
- `docs/` — architecture, controls, gameplay, and build documentation.

## Reproducible checks

Run the CSV decoder, SC probe, and SC string index unit tests:

```sh
python3 -m unittest discover -s tests -v
```

Index candidate SC resource identifiers (metadata only):

```sh
python3 tools/supercell_sc_strings.py /path/to/assets/sc
```

Probe SC container metadata without writing proprietary decoded payloads:

```sh
python3 tools/supercell_sc_probe.py /path/to/assets/sc
```

Decode CSV containers from the APK's extracted `assets/csv/` directory:

```sh
python3 tools/supercell_csv.py /path/to/assets/csv -o /tmp/magicclash-csv
```

The decoder writes files only to the output directory. Do not commit decoded proprietary payloads.

## Important note

The repository contains documentation, metadata tooling, and a validated CSV decoder. The outer compression of the `.sc` files has been probed, but their proprietary object/texture/movie-clip schema is not yet decoded or rendered. There is no playable J2ME build yet.
