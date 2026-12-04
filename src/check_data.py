"""Periksa snapshot asli terhadap hash yang dipakai menghasilkan angka final."""
import argparse
import hashlib
import json
from pathlib import Path


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--raw-dir', type=Path, default=Path('data/raw'))
    args = parser.parse_args()
    expected = json.loads(Path('results/run_manifest.json').read_text())['source_sha256']
    for name, digest in expected.items():
        path = args.raw_dir / name
        if not path.is_file():
            raise FileNotFoundError(f'Salin CSV asli ke {path}; lihat data/README.md')
        # Streaming hash membatasi penggunaan memori untuk file yang besar.
        with path.open('rb') as source:
            actual = hashlib.file_digest(source, 'sha256').hexdigest()
        if actual != digest:
            raise ValueError(f'{name}: snapshot berbeda; angka final tidak dijamin sama.')
        print(f'OK {name}: SHA-256 cocok')


if __name__ == '__main__':
    main()
