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

Generate a metadata-only archive inventory with:

```sh
python3 tools/apk_inventory.py /path/to/clash-of-clans-5-2.apk -o research/apk-inventory.json
```

## Current milestone

**MC-001 — APK Baseline & Asset Inventory** (initial pass)

- [x] Locate and reopen the uploaded APK.
- [x] Validate ZIP archive integrity.
- [x] Record source SHA-256 and archive inventory.
- [x] Identify high-level asset groups and candidate data tables.
- [ ] Decode and document the proprietary asset/container format.
- [ ] Decode binary Android manifest and identify exact package/version metadata.
- [ ] Build a safe, reproducible asset extraction/conversion pipeline.

See [`research/MC-001-apk-baseline.md`](research/MC-001-apk-baseline.md) for evidence and limitations.

## Runtime target

Initial engineering target: **MIDP 2.0 / CLDC 1.1**, with an adaptive renderer for supported J2ME screen sizes and a keypad-first control scheme. Final device profiles and performance budgets will be documented after the rendering prototype is measured.

## Repository structure

- `research/` — source provenance, inventories, format notes, and reverse-engineering evidence.
- `tools/` — deterministic inspection and conversion utilities.
- `src/` — J2ME application and game systems (to be added after the source/data pipeline is understood).
- `tests/` — automated format, parser, simulation, and regression tests.
- `docs/` — architecture, controls, gameplay, and build documentation.

## Important note

This repository currently contains project documentation and metadata tooling only. No playable J2ME build or verified asset decoder exists yet.
