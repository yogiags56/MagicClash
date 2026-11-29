#!/usr/bin/env python3
"""Create a reproducible, metadata-only inventory of the MagicClash source APK.

No asset payloads are extracted or modified. Uses only Python's standard library.
"""
from __future__ import annotations
import argparse, hashlib, json, pathlib, zipfile
from collections import Counter


def sha256_file(path: pathlib.Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b''):
            h.update(chunk)
    return h.hexdigest()


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument('apk', type=pathlib.Path)
    ap.add_argument('-o', '--output', type=pathlib.Path, default=pathlib.Path('apk-inventory.json'))
    args = ap.parse_args()
    counts = Counter()
    entries = []
    with zipfile.ZipFile(args.apk) as zf:
        bad = zf.testzip()
        for info in zf.infolist():
            name = info.filename
            top = name.split('/', 1)[0] if '/' in name else '<root>'
            counts[top] += 1
            row = {
                'path': name,
                'size_bytes': info.file_size,
                'compressed_size_bytes': info.compress_size,
                'zip_compression': info.compress_type,
            }
            if name.startswith(('assets/csv/', 'assets/sc/')):
                data = zf.read(info)
                row['sha256'] = hashlib.sha256(data).hexdigest()
                row['header_hex_16'] = data[:16].hex()
            entries.append(row)
        report = {
            'schema_version': 1,
            'source_apk': args.apk.name,
            'source_size_bytes': args.apk.stat().st_size,
            'source_sha256': sha256_file(args.apk),
            'zip_test': 'ok' if bad is None else f'failed: {bad}',
            'entry_count': len(entries),
            'top_level_entry_counts': dict(sorted(counts.items())),
            'entries': entries,
        }
    args.output.write_text(json.dumps(report, indent=2) + '\n', encoding='utf-8')
    print(f"Wrote {args.output}; {report['entry_count']} entries; ZIP {report['zip_test']}")


if __name__ == '__main__':
    main()
