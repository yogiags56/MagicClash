#!/usr/bin/env python3
"""Decode legacy Supercell CSV containers (0x5D / dictionary / u32 size / raw LZMA1).

This handles the legacy CSV container only. It does not decode .sc movie clips,
textures, APK encryption, or any network protocol.
"""
from __future__ import annotations

import argparse
import lzma
import pathlib
import struct
import sys

MAGIC_PROPERTIES = 0x5D
DEFAULT_MAX_OUTPUT = 64 * 1024 * 1024


class DecodeError(ValueError):
    """Raised when a Supercell CSV container is invalid or unsupported."""


def decode_bytes(data: bytes, *, max_output: int = DEFAULT_MAX_OUTPUT) -> bytes:
    if len(data) < 9:
        raise DecodeError("input shorter than 9-byte Supercell CSV header")
    props = data[0]
    if props != MAGIC_PROPERTIES:
        raise DecodeError(f"unsupported LZMA properties byte 0x{props:02x}; expected 0x5d")
    dict_size = struct.unpack_from("<I", data, 1)[0]
    expected_size = struct.unpack_from("<I", data, 5)[0]
    if dict_size == 0:
        raise DecodeError("invalid zero LZMA dictionary size")
    if expected_size > max_output:
        raise DecodeError(f"declared output {expected_size} exceeds limit {max_output}")

    # LZMA properties byte packs lc/lp/pb as (pb * 5 + lp) * 9 + lc.
    lc = props % 9
    remainder = props // 9
    lp = remainder % 5
    pb = remainder // 5
    if pb > 4 or lp > 4 or lc > 8 or lc + lp > 4:
        raise DecodeError("invalid LZMA1 property tuple")

    try:
        decoder = lzma.LZMADecompressor(
            format=lzma.FORMAT_RAW,
            filters=[{
                "id": lzma.FILTER_LZMA1,
                "dict_size": dict_size,
                "lc": lc,
                "lp": lp,
                "pb": pb,
            }],
        )
        # These legacy CSV streams omit an EOS marker; the header's
        # uncompressed-size field is authoritative.
        output = decoder.decompress(data[9:], max_length=expected_size + 1)
    except (lzma.LZMAError, EOFError) as exc:
        raise DecodeError(f"LZMA1 decompression failed: {exc}") from exc

    if len(output) != expected_size:
        raise DecodeError(
            f"decoded size mismatch: header={expected_size}, actual={len(output)}"
        )
    return output


def decode_file(source: pathlib.Path, destination: pathlib.Path, *, max_output: int) -> tuple[int, int]:
    raw = source.read_bytes()
    decoded = decode_bytes(raw, max_output=max_output)
    try:
        decoded.decode("utf-8-sig")
    except UnicodeDecodeError as exc:
        raise DecodeError(f"decoded payload is not UTF-8: {exc}") from exc
    destination.parent.mkdir(parents=True, exist_ok=True)
    destination.write_bytes(decoded)
    return len(raw), len(decoded)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=pathlib.Path, help="one .csv container or a directory of containers")
    parser.add_argument("-o", "--output", type=pathlib.Path, required=True, help="output directory")
    parser.add_argument(
        "--max-output",
        type=int,
        default=DEFAULT_MAX_OUTPUT,
        help="maximum decoded bytes per file (default: 64 MiB)",
    )
    args = parser.parse_args()
    if args.max_output < 1:
        parser.error("--max-output must be positive")

    files = [args.source] if args.source.is_file() else sorted(args.source.rglob("*.csv"))
    if not files:
        print("No .csv files found", file=sys.stderr)
        return 2

    failures = 0
    for source in files:
        relative = pathlib.Path(source.name) if args.source.is_file() else source.relative_to(args.source)
        destination = args.output / relative
        try:
            packed, unpacked = decode_file(source, destination, max_output=args.max_output)
            print(f"OK {source} -> {destination} ({packed} -> {unpacked} bytes)")
        except (OSError, DecodeError) as exc:
            failures += 1
            print(f"FAIL {source}: {exc}", file=sys.stderr)

    print(f"Decoded {len(files) - failures}/{len(files)} file(s)")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
