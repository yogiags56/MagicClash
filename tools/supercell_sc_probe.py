#!/usr/bin/env python3
"""Inspect the outer compression wrapper of legacy Supercell .sc containers.

This is a reconnaissance tool only: it does not parse or export sprites,
textures, movie clips, or proprietary object records.
"""
from __future__ import annotations

import argparse
import json
import lzma
import pathlib
import re
import struct
import sys

MAX_OUTPUT = 128 * 1024 * 1024
HEADER_SIZE = 9


class ProbeError(ValueError):
    pass


def inspect_bytes(data: bytes, *, max_output: int = MAX_OUTPUT) -> dict:
    if len(data) < HEADER_SIZE:
        raise ProbeError("input shorter than 9-byte outer header")

    props = data[0]
    if props != 0x5D:
        raise ProbeError(f"unsupported LZMA properties byte 0x{props:02x}")
    dictionary_size, declared_size = struct.unpack_from("<II", data, 1)
    if dictionary_size != 0x40000:
        raise ProbeError(f"unexpected dictionary size 0x{dictionary_size:x}")
    if declared_size > max_output:
        raise ProbeError(
            f"declared output {declared_size} exceeds limit {max_output}"
        )

    lc = props % 9
    remainder = props // 9
    lp = remainder % 5
    pb = remainder // 5
    if pb > 4 or lp > 4 or lc > 8 or lc + lp > 4:
        raise ProbeError("invalid LZMA1 property tuple")

    limit = min(max_output, declared_size + 2)
    try:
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
        output = decoder.decompress(data[HEADER_SIZE:], max_length=limit)
    except (lzma.LZMAError, EOFError) as exc:
        raise ProbeError(f"raw LZMA1 probe failed: {exc}") from exc

    strings = [
        item.decode("ascii", "replace")
        for item in re.findall(rb"[\x20-\x7e]{4,}", output)[:32]
    ]
    return {
        "compressed_payload_bytes": len(data) - HEADER_SIZE,
        "properties": props,
        "dictionary_size": dictionary_size,
        "declared_size": declared_size,
        "probe_output_size": len(output),
        "size_delta": len(output) - declared_size,
        "output_limit_reached": len(output) == limit and not decoder.needs_input,
        "eos_marker_seen": decoder.eof,
        "all_input_consumed": decoder.needs_input,
        "decoded_prefix_hex": output[:32].hex(" "),
        "printable_strings_sample": strings,
    }


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path,
                        help="one .sc file or a directory of .sc files")
    parser.add_argument("--max-output", type=int, default=MAX_OUTPUT,
                        help="maximum probe output per file (default: 128 MiB)")
    parser.add_argument("--json", action="store_true",
                        help="emit JSON instead of human-readable lines")
    args = parser.parse_args()
    if args.max_output < 1:
        parser.error("--max-output must be positive")

    files = [args.source] if args.source.is_file() else sorted(args.source.rglob("*.sc"))
    if not files:
        print("No .sc files found", file=sys.stderr)
        return 2

    rows = []
    failures = 0
    for path in files:
        try:
            result = inspect_bytes(path.read_bytes(), max_output=args.max_output)
            result["file"] = str(path)
            rows.append(result)
        except (OSError, ProbeError) as exc:
            failures += 1
            rows.append({"file": str(path), "error": str(exc)})

    if args.json:
        print(json.dumps(rows, indent=2))
    else:
        for row in rows:
            if "error" in row:
                print(f"FAIL {row['file']}: {row['error']}")
                continue
            print(
                f"{row['file']}: declared={row['declared_size']} "
                f"probe={row['probe_output_size']} delta={row['size_delta']} "
                f"eos={row['eos_marker_seen']} "
                f"all_input_consumed={row['all_input_consumed']}"
            )
            for value in row["printable_strings_sample"][:8]:
                print(f"  string: {value}")
    print(f"Inspected {len(files) - failures}/{len(files)} file(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
