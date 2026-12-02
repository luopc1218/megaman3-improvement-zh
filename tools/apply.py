#!/usr/bin/env python3
"""Apply the bundled combined release after verifying the source and patch."""
import argparse
import hashlib
import json
from pathlib import Path
from build import apply_ips

ROOT = Path(__file__).resolve().parents[1]

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='Clean Mega Man 3 USA ROM matching release manifest')
    parser.add_argument('--output', type=Path, required=True)
    args = parser.parse_args()
    if args.input.resolve() == args.output.resolve():
        parser.error('Output must differ from input')
    manifest = json.loads((ROOT/'patches/release-v0.2.0-alpha.json').read_text())
    source = args.input.read_bytes()
    if hashlib.sha256(source).hexdigest() != manifest['source']['sha256']:
        parser.error('Source SHA-256 mismatch; use the clean USA ROM documented in README.md')
    patch = (ROOT/'patches'/manifest['patch']['name']).read_bytes()
    if hashlib.sha256(patch).hexdigest() != manifest['patch']['sha256']:
        parser.error('Patch SHA-256 mismatch')
    target = apply_ips(source, patch)
    if hashlib.sha256(target).hexdigest() != manifest['target']['sha256']:
        parser.error('Output SHA-256 mismatch; nothing written')
    args.output.parent.mkdir(parents=True, exist_ok=True)
    args.output.write_bytes(target)
    print(f'Created: {args.output}')
    print(f'SHA-256: {manifest["target"]["sha256"]}')

if __name__ == '__main__':
    main()
