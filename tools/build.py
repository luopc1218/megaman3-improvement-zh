#!/usr/bin/env python3
"""Build an intro-only Chinese localization from an existing Improvement 3.1 ROM."""
import argparse
import hashlib
import json
import zipfile
import zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]

def apply_ips(original, patch):
    if patch[:5] != b'PATCH':
        raise ValueError('Not an IPS patch')
    result = bytearray(original)
    pos = 5
    while patch[pos:pos+3] != b'EOF':
        if pos+5 > len(patch):
            raise ValueError('Truncated IPS record')
        offset = int.from_bytes(patch[pos:pos+3], 'big')
        size = int.from_bytes(patch[pos+3:pos+5], 'big')
        pos += 5
        if size:
            chunk = patch[pos:pos+size]
            if len(chunk) != size:
                raise ValueError('Truncated IPS data')
            pos += size
        else:
            if pos+3 > len(patch):
                raise ValueError('Truncated IPS RLE')
            size = int.from_bytes(patch[pos:pos+2], 'big')
            chunk = patch[pos+2:pos+3]*size
            pos += 3
        end = offset+len(chunk)
        result.extend(bytes(max(0,end-len(result))))
        result[offset:end] = chunk
    pos += 3
    if len(patch)-pos == 3:
        size = int.from_bytes(patch[pos:], 'big')
        result = result[:size]+bytes(max(0,size-len(result)))
    elif pos != len(patch):
        raise ValueError('Unexpected IPS trailing data')
    return bytes(result)

def ips_diff(before, after):
    source_size = len(before)
    before = before[:len(after)] + bytes(max(0, len(after)-len(before)))
    result = bytearray(b'PATCH')
    i = 0
    while i < len(before):
        if before[i] == after[i]:
            i += 1
            continue
        start = i
        while i < len(before) and before[i] != after[i] and i-start < 65535:
            i += 1
        chunk = after[start:i]
        result += start.to_bytes(3, 'big') + len(chunk).to_bytes(2, 'big') + chunk
    # Ensure expansion reaches the last byte even if the tail is zero-filled.
    if len(after) > source_size:
        result += (len(after)-1).to_bytes(3, 'big') + b'\x00\x01' + after[-1:]
    result += b'EOF'
    if len(after) < source_size:
        result += len(after).to_bytes(3, 'big')
    return result

def build(original):
    rom = bytearray(original)
    if len(rom) != 0xc0010 or rom[:6] != b'NES\x1a\x20\x20':
        raise ValueError('Expected a headered, 768 KiB Improvement 3.1 USA ROM')
    # Verify code and scripts we depend upon before modifying anything.
    expected = {
        0x3c210: bytes.fromhex('bd3f848502bd4f848503a000'),
        0x7c25c: bytes.fromhex('a9668d205109018d2151c61b4cacc4'),
        0x3c490: bytes.fromhex('22c11c131e00131d'),
    }
    for offset, value in expected.items():
        if rom[offset:offset+len(value)] != value:
            raise ValueError(f'Unsupported ROM bytes at {offset:#x}')
    # Fixed-bank trampoline area and spare CHR must really be unused.
    if any(rom[0x7ff38:0x7ff4c]) or any(rom[0x7ff8a:0x7ff9a]):
        raise ValueError('IRQ trampoline location is occupied')
    for p in range(16):
        start=0x80010+(0xc0+2*p)*0x400
        if set(rom[start:start+0x800]) != {0xff}:
            raise ValueError(f'CHR space for page {p} is not free')
    pages = json.loads((ROOT/'assets/intro.zh-CN.json').read_text())
    glyphs = json.loads((ROOT/'assets/unifont-subset.json').read_text())
    # Blank page font before the first script has been loaded.
    rom[0xb0010:0xb0810] = bytes(0x800)
    # $07FD is outside the intro's 93-byte VRAM command at $0780-$07DC.
    # Latch X only when the new script is actually queued, rather than using
    # $053F, which the engine advances before fading out the previous page.
    if any(rom[0x3c230:0x3c237]):
        raise ValueError('Text latch trampoline location is occupied')
    rom[0x3c210:0x3c213] = bytes.fromhex('202082')
    rom[0x3c230:0x3c237] = bytes.fromhex('8efd07bd3f8460')
    cursor = 0x3c490
    for page_s, lines in pages.items():
        page = int(page_s)
        assert len(lines)==2 and all(len(s)<=10 for s in lines)
        chars = list(dict.fromkeys(''.join(lines)))
        assert len(chars)*4 < 128
        tile_ids = {c:1+i*4 for i,c in enumerate(chars)}
        bank=bytearray(0x800)  # first tile stays blank, no tile ID $FF
        for c,first in tile_ids.items():
            pixels=[int(row,16) for row in glyphs[c]]
            for quadrant in range(4):
                tx=quadrant%2;ty=quadrant//2
                bitmap=bytes(((pixels[ty*8+y] >> (8 if tx==0 else 0)) & 255) for y in range(8))
                # Use palette index 1, matching the original intro text.
                start=(first+quadrant)*16
                bank[start:start+16]=bitmap+bytes(8)
        start=0x80010+(0xc0+2*page)*0x400
        rom[start:start+0x800]=bank
        script=bytearray()
        for row,text in enumerate(lines):
            for half in range(2):
                tiles=[]
                for c in text:
                    first=tile_ids[c]+half*2
                    tiles.extend([first,first+1])
                # Always overwrite the complete text rectangle to avoid leftovers.
                padding=(20-len(tiles))//2
                tiles=[0]*padding+tiles+[0]*(20-padding-len(tiles))
                address=0x22c6+row*0x40+half*0x20
                script+=bytes([address>>8,address&255,19])+bytes(tiles)
        script.append(255)
        assert len(script)==93 and len(script)<128
        assert cursor+len(script)<=0x3c9c0
        pointer=cursor-0x3c010+0x8000
        rom[0x3c44f+page]=pointer&255
        rom[0x3c45f+page]=pointer>>8
        rom[cursor:cursor+len(script)]=script
        cursor+=len(script)
    # Replace intro IRQ font selection, using the latched visible page $07FD.
    # Font banks $C2/$C3 ... $DE/$DF live in otherwise-unused CHR space.
    # Original X-delay is retained; trampoline leaves game IRQ path untouched.
    trampoline=bytes.fromhex('adfd070a09c08d205109018d2151c61b4cacc4')
    rom[0x7ff38:0x7ff38+len(trampoline)]=trampoline  # CPU $FF28
    rom[0x7c25c:0x7c25f]=bytes.fromhex('4c28ff')
    # The original intro can leave CHR state cached across frames. Ensure the
    # picture's CHR banks are restored in NMI before the text IRQ switches them.
    # Outside intro mode ($F8 == 5), preserve the original $1B condition.
    if rom[0x7c09f:0x7c0a6] != bytes.fromhex('a51bf0032045ff'):
        raise ValueError('Unsupported NMI bank restore routine')
    rom[0x7c09f:0x7c0a6] = bytes.fromhex('4c7affeaeaeaea')
    rom[0x7ff8a:0x7ff9a] = bytes.fromhex('a51bd006a5f8c905d0032045ff4c96c0')
    return bytes(rom)

def main():
    ap=argparse.ArgumentParser(description=__doc__)
    ap.add_argument('input',type=Path,help='Existing Mega Man 3 Improvement 3.1 USA ROM')
    ap.add_argument('--improvement-patch', type=Path, help='Upstream USA IPS or its original ZIP; input must be clean USA ROM')
    ap.add_argument('--output',type=Path,required=True)
    ap.add_argument('--patch',type=Path,help='Localization-only IPS, applied after Improvement')
    ap.add_argument('--combined-patch',type=Path,help='Combined IPS for clean USA ROM; requires --improvement-patch')
    args=ap.parse_args()
    if args.input.resolve()==args.output.resolve():
        ap.error('Output must differ from input')
    if args.combined_patch and not args.improvement_patch:
        ap.error('--combined-patch requires a clean ROM and --improvement-patch')
    original=args.input.read_bytes()
    source=original
    source_hash=hashlib.sha256(original).hexdigest()
    if args.improvement_patch:
        if len(original) != 393232 or original[:4] != b'NES\x1a' or zlib.crc32(original[16:]) != 0x603aaa57:
            ap.error('Upstream patch requires clean Mega Man 3 USA, payload CRC32 603AAA57')
        if args.improvement_patch.suffix.lower()=='.zip':
            with zipfile.ZipFile(args.improvement_patch) as archive:
                patch=archive.read('Megaman3 Improvement.ips')
        else:
            patch=args.improvement_patch.read_bytes()
        original=apply_ips(original,patch)
    localized=build(original)
    args.output.parent.mkdir(parents=True,exist_ok=True)
    args.output.write_bytes(localized)
    if args.patch:
        args.patch.parent.mkdir(parents=True,exist_ok=True)
        args.patch.write_bytes(ips_diff(original,localized))
    if args.combined_patch:
        args.combined_patch.parent.mkdir(parents=True,exist_ok=True)
        args.combined_patch.write_bytes(ips_diff(source,localized))
    print(json.dumps({'source_sha256':source_hash, 'improvement_sha256':hashlib.sha256(original).hexdigest(),
                      'output_sha256':hashlib.sha256(localized).hexdigest(),
                      'output':str(args.output)},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
