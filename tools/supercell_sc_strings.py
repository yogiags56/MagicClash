#!/usr/bin/env python3
"""Index length-prefixed ASCII identifier candidates in Supercell .sc files.

This is a metadata-only heuristic. It does not parse object records or export
proprietary graphics. Candidate strings are reported only when the preceding
byte equals the ASCII byte length.
"""
from __future__ import annotations

import argparse
import json
import lzma
import pathlib
import re
import struct
import sys


class ScFormatError(ValueError):
    pass


def decompress_sc(data: bytes, max_output: int = 128 * 1024 * 1024) -> tuple[bytes, int]:
    if len(data) < 9:
        raise ScFormatError("input shorter than 9-byte header")
    props = data[0]
    if props != 0x5D:
        raise ScFormatError(f"unsupported properties byte 0x{props:02x}")
    dictionary_size, declared_size = struct.unpack_from("<II", data, 1)
    if dictionary_size != 0x40000:
        raise ScFormatError(f"unexpected dictionary size 0x{dictionary_size:x}")
    if declared_size > max_output:
        raise ScFormatError(f"declared size {declared_size} exceeds limit {max_output}")
    lc = props % 9
    rem = props // 9
    lp = rem % 5
    pb = rem // 5
    decoder = lzma.LZMADecompressor(
        format=lzma.FORMAT_RAW,
        filters=[{
            "id": lzma.FILTER_LZMA1,
            "dict_size": dictionary_size,
            "lc": lc,
            "lp": lp,
            "pb": pb,
        }],
    )
    try:
        decoded = decoder.decompress(data[9:], max_length=min(max_output, declared_size + 2))
    except lzma.LZMAError as exc:
        raise ScFormatError(f"LZMA decompression failed: {exc}") from exc
    return decoded, declared_size


def find_candidates(decoded: bytes, min_length: int = 4) -> list[dict]:
    pattern = re.compile(rb"[A-Za-z_][A-Za-z0-9_]{%d,}" % (min_length - 1))
    found = []
    for match in pattern.finditer(decoded):
        value = match.group()
        if len(value) > 255 or match.start() == 0:
            continue
        if decoded[match.start() - 1] != len(value):
            continue
        found.append({
            "offset": match.start(),
            "length": len(value),
            "name": value.decode("ascii"),
        })
    return found


def index_file(path: pathlib.Path, max_output: int, min_length: int) -> dict:
    decoded, declared_size = decompress_sc(path.read_bytes(), max_output=max_output)
    entries = find_candidates(decoded, min_length=min_length)
    unique = list(dict.fromkeys(item["name"] for item in entries))
    return {
        "file": str(path),
        "declared_size": declared_size,
        "decoded_size": len(decoded),
        "size_delta": len(decoded) - declared_size,
        "candidate_occurrences": len(entries),
        "unique_candidate_names": len(unique),
        "entries": entries,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path, help="one .sc file or directory")
    parser.add_argument("--max-output", type=int, default=128 * 1024 * 1024)
    parser.add_argument("--min-length", type=int, default=4)
    parser.add_argument("--json", action="store_true", help="emit all candidate entries as JSON")
    args = parser.parse_args()
    if args.max_output < 1 or not 1 <= args.min_length <= 255:
        parser.error("invalid output limit or minimum string length")
    files = [args.source] if args.source.is_file() else sorted(args.source.rglob("*.sc"))
    if not files:
        print("No .sc files found", file=sys.stderr)
        return 2
    results = []
    failures = 0
    for path in files:
        try:
            results.append(index_file(path, args.max_output, args.min_length))
        except (OSError, ScFormatError) as exc:
            failures += 1
            results.append({"file": str(path), "error": str(exc)})
    if args.json:
        print(json.dumps(results, indent=2))
    else:
        for item in results:
            if "error" in item:
                print(f"FAIL {item['file']}: {item['error']}")
            else:
                print(
                    f"{item['file']}: candidates={item['candidate_occurrences']} "
                    f"unique={item['unique_candidate_names']} "
                    f"decoded={item['decoded_size']} delta={item['size_delta']}"
                )
                for entry in item["entries"][:12]:
                    print(f"  0x{entry['offset']:08x}  {entry['name']}")
    print(f"Indexed {len(files) - failures}/{len(files)} file(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
