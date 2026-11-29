# MC-002 — Legacy CSV container decoder

## Result

The 31 files in `assets/csv/` from the supplied APK were decoded successfully with a reproducible Python implementation. The format is confirmed for this APK's CSV files:

| Offset | Size | Meaning |
|---|---:|---|
| `0x00` | 1 byte | LZMA1 properties, observed as `0x5D` |
| `0x01` | 4 bytes | LZMA dictionary size, little-endian; observed as `0x00040000` (256 KiB) |
| `0x05` | 4 bytes | Decoded output size, little-endian unsigned integer |
| `0x09` | remaining | Raw LZMA1 stream |

For the observed `0x5D` property byte, the LZMA1 tuple is `lc=3, lp=0, pb=2`. The legacy CSV streams can be decoded using the declared output size as the boundary; the decoder validates that the produced byte count matches that size exactly.

## Validation against the supplied APK

- Input source: `clash-of-clans-5-2.apk`
- Files tested: 31 of 31
- Total decoded text: 1,057,361 bytes
- All decoded payloads passed UTF-8 validation.
- All 31 decoded files were parsed with Python's CSV reader.
- Decoded proprietary CSV payloads are not stored in this repository.

Representative table shapes (CSV reader row count includes header/type rows):

| File | Parsed rows | Columns |
|---|---:|---:|
| `buildings.csv` | 186 | 89 |
| `characters.csv` | 82 | 56 |
| `heroes.csv` | 82 | 40 |
| `spells.csv` | 26 | 38 |
| `resources.csv` | 6 | 13 |
| `townhall_levels.csv` | 12 | 34 |
| `texts.csv` | 1,289 | 12 |

The table files provide a concrete foundation for later game-data mapping: buildings, characters, heroes, spells, resources, progression, NPC villages, projectiles, effects, obstacles, and localized text are represented in the source APK. This does not yet prove that every online feature can or should be reused in the offline game.

## Tooling

- `tools/supercell_csv.py` — standard-library decoder with a 64 MiB per-file output limit, header checks, exact decoded-size validation, UTF-8 validation, and directory batch mode.
- `tests/test_supercell_csv.py` — synthetic round-trip, bad-header, size-limit, and truncation tests.

Run unit tests:

```sh
python3 -m unittest discover -s tests -v
```

Decode a directory of CSV containers:

```sh
python3 tools/supercell_csv.py path/to/assets/csv -o /tmp/magicclash-csv
```

The tool writes decoded files only to the chosen output directory. Do not commit decoded proprietary payloads to this repository.

## Scope boundary

This decoder is specifically validated for the APK's `assets/csv/*.csv` files. It is **not** an `.sc` sprite/movie-clip decoder. The same leading bytes are visible in sampled `.sc` files, but their payload boundaries and internal format have not been proven by this CSV work. No `.sc` extraction or rendering is claimed.

## Next: MC-003

1. Verify the APK package name and internal app version from the binary Android manifest/resources.
2. Trace native `ResourceManager`, `DataLoaderFactory`, and `CSVTable` code paths to corroborate how tables are loaded.
3. Begin independent analysis of `.sc` containers and their referenced texture data.
4. Decode one small, low-risk visual sample and compare the result against the original app before attempting the large atlases.
