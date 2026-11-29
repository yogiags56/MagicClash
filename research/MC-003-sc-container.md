# MC-003 — Proprietary SC container reconnaissance

## Scope

This stage investigates the 20 files under `assets/sc/` in the user-supplied `clash-of-clans-5-2.apk`. It is a format-reconnaissance report, not a claim that sprite atlases or movie clips have been reconstructed.

## Source identity

The APK used for this examination is identified by SHA-256:

`ad07d11c127fb082596538565473173554f760f34fef686d2b13dbf18cd37178`

The APK ZIP archive passed its integrity test. The `.sc` inventory contains 20 files.

## Observed outer header

All 20 sampled `.sc` files begin with the following 9-byte pattern:

| Offset | Size | Observation |
|---|---:|---|
| `0x00` | 1 byte | LZMA properties byte `0x5D` |
| `0x01` | 4 bytes | Little-endian dictionary size `0x00040000` (256 KiB) |
| `0x05` | 4 bytes | Little-endian size-like field |
| `0x09` | remainder | Raw LZMA1 payload candidate |

For `0x5D`, the LZMA1 property tuple is `lc=3, lp=0, pb=2`. This matches the outer compression parameters observed in the CSV containers.

## Decompression probe

A raw LZMA1 probe using the parameters above produced output from all 20 `.sc` payloads. The decompressor was allowed to emit up to two bytes beyond the header size to measure the discrepancy without silently truncating it.

- 8 files emitted exactly the size declared in the header.
- 12 files emitted one byte more than the header field.
- The tested streams did not report an LZMA end-of-stream marker.
- The first decoded bytes vary by asset group and look like structured binary records, not a directly displayable PNG/JPEG payload.

Representative decoded prefixes:

| File | Header size | Probe output size | First 8 decoded bytes |
|---|---:|---:|---|
| `background_npc.sc` | 5,243,092 | 5,243,093 | `01 00 01 00 01 00 00 00` |
| `buildings.sc` | 68,328,465 | 68,328,466 | `CA 06 0A 04 01 00 0B 00` |
| `characters.sc` | 33,489,553 | 33,489,554 | `30 0C 67 02 01 00 00 00` |
| `debug.sc` | 8,890 | 8,891 | `02 00 08 00 01 00 09 00` |
| `env.sc` | 684,583 | 684,583 | `02 00 06 00 01 00 00 00` |
| `ui.sc` | 32,667,376 | 32,667,377 | `6E 03 D5 03 01 00 CA 05` |

### Important size-field warning

The header's size-like field cannot yet be treated as a universal exact decompressed length for `.sc` files. Twelve of twenty probes emitted one additional byte. The decoder must preserve this discrepancy as evidence and must not silently drop or append bytes until the container semantics are understood.

The absence of an EOS marker also means that a generic LZMA decoder's `eof` flag is not a reliable success criterion for these streams. The probe's output count and input-consumption state are recorded separately.

## Asset inventory implications

The archive contains standard and low-resolution variants for several resource groups, including:

- `background_npc.sc` / `background_npc_lowres.sc`
- `background_player.sc` / `background_player_lowres.sc`
- `buildings.sc` / `buildings_lowres.sc`
- `characters.sc` / `characters_lowres.sc`
- `clouds.sc` / `clouds_lowres.sc`
- `matchsearch.sc` / `matchsearch_lowres.sc`
- `ui.sc` / `ui_lowres.sc`

This confirms that the source package carries alternative resolution resource groups. It does not yet establish how the runtime chooses them or whether they can be used directly as J2ME assets.

## Native loader evidence

The APK's ARM native library is an ELF 32-bit ARM EABI shared object. Its exported/dynamic symbol table includes names such as:

- `ResourceManager::getMovieClip`
- `ResourceManager::getSupercellSWF`
- `ResourceManager::getDataLoader`
- `DataLoaderFactory`
- `LogicDataTableResource`
- `CSVTable`

These names corroborate a native resource-loading and movie-clip abstraction. They do not disclose the complete `.sc` serialization schema by themselves.

## Current conclusion

1. The `.sc` files use an outer raw-LZMA-like wrapper with the same observed properties byte and dictionary size as the CSV data.
2. The decompressed payload is structured binary data, not directly displayable image data.
3. The size field has a one-byte discrepancy in 12 of 20 files and needs further explanation.
4. No sprite, texture, animation, or movie-clip object has yet been fully parsed or rendered.
5. No extracted proprietary payloads are committed to this repository.

## Next investigation tasks

1. Decode the Android binary manifest and resources to verify package identity and internal app version.
2. Inspect the native loader's resource path and movie-clip parsing routines; use symbol references and disassembly as evidence.
3. Build a lossless SC decompression probe that records both declared and actual output lengths without discarding bytes.
4. Compare standard and low-resolution pairs to identify shared headers, object counts, and texture references.
5. Start with the small `debug.sc` and `overlay.sc` containers before attempting the large building, character, and UI atlases.
6. Identify texture/image payload boundaries and reconstruct one small visual object end-to-end before implementing an exporter.

## Reproducibility notes

The APK is not stored in this repository. Re-run the inventory and probes against the user-supplied APK identified by the SHA-256 above. Keep proprietary decoded payloads local; commit only tools, metadata, test fixtures, and format documentation.

## Small-container string evidence

A bounded raw-LZMA probe of the small `debug.sc` payload produced 8,891 bytes. Printable strings include `debug_menu`, `debug_menu_button`, `debug_menu_item`, `debug_menu_text`, `debug_menu_wide`, and `preview_menu`. The `overlay.sc` probe exposed identifiers including `overlay_additive_SnowEffect`, `screen_overlay`, `additive`, and `multiply`.

These strings support the interpretation that the decompressed payload contains named UI/movie-clip resources and rendering-related metadata. They do not yet identify the binary record boundaries or prove how referenced bitmap/shape data is encoded.

## Probe utility and tests

- `tools/supercell_sc_probe.py` performs a bounded, metadata-only decompression probe. It reports declared and observed output sizes, the size delta, EOS/input-consumption flags, a short decoded prefix, and a sample of printable strings. It does not write decoded payloads.
- `tests/test_supercell_sc_probe.py` covers exact-size output, a preserved one-byte discrepancy, malformed headers, unsupported properties, and output-size limits.

Run the probe against the extracted SC directory:

```sh
python3 tools/supercell_sc_probe.py /path/to/assets/sc
```

Emit machine-readable metadata:

```sh
python3 tools/supercell_sc_probe.py /path/to/assets/sc --json
```

The probe deliberately does not normalize the one-byte discrepancy or claim to parse the SC object format.
