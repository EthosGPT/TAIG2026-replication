"""Check the reviewed public preview set. Optional local comparison against rebuilt PDFs."""
import argparse
import csv
from pathlib import Path
import struct
import subprocess
from tempfile import TemporaryDirectory
import xml.etree.ElementTree as ET
import zlib

ROOT = Path(__file__).resolve().parents[1]
PUBLIC = ROOT / 'previews'
# The only empirical previews are rasterized paper figures. Figure 3 begins at
# the gap before row two so the Kenya table and priority scores stay private.
RASTERS = {
    1: ('Print-1', 1344),
    2: ('Print-2', 1344),
    3: ('Print-3-Mechanism', 1344),
    4: ('Print-4', 1044),
    5: ('Print-5', 1344)
}
VECTORS = {'Print-1.svg', 'comparison.svg'}


def require(ok, reason):
    if not ok:
        raise ValueError(reason)


def check_png(path):
    data = path.read_bytes()
    require(data[:8] == b'\x89PNG\r\n\x1a\n', f'Invalid PNG signature in {path.name}')
    pos = 8
    while pos < len(data):
        size, chunk = struct.unpack('>I4s', data[pos:pos+8])
        require(chunk in {b'IHDR', b'IDAT', b'IEND', b'sRGB', b'pHYs'}, f'Review extra metadata in {path.name}')
        end = pos + 8 + size
        check, = struct.unpack('>I', data[end:end+4])
        require(check == zlib.crc32(data[pos+4:end]), f'Corrupt PNG chunk in {path.name}')
        pos = end + 4
        if chunk == b'IEND':
            require(pos == len(data), f'Extra payload after PNG in {path.name}')
            return
    raise ValueError(f'Missing final chunk in {path.name}')


def check_svg(path):
    doc = ET.parse(path)
    for node in doc.iter():
        tag = node.tag.split('}')[-1]
        require(tag not in {'script', 'image', 'foreignObject'}, f'Unexpected element in {path.name}')
        for attr, value in node.attrib.items():
            local = attr.split('}')[-1]
            require(not local.startswith(('data-', 'on')), f'Review extension data in {path.name}')
            require(local != 'href' or value.startswith('#'), f'External link in {path.name}')


def compare():
    from PIL import Image
    with TemporaryDirectory() as tmp:
        for number, (stem, width) in RASTERS.items():
            pdf = ROOT / 'output' / f'Print-{number}.pdf'
            require(pdf.is_file(), f'Rebuild the study figures before comparing {pdf.name}')
            cmd = ['pdftocairo', '-scale-to-x', str(width), '-scale-to-y', '-1']
            if number == 3:
                cmd.extend(['-y', '630', '-H', '1186', '-W', '1344'])
            cmd.extend(['-png', '-singlefile', str(pdf), str(Path(tmp)/stem)])
            subprocess.run(cmd, check=True)
            with Image.open(Path(tmp)/(stem+'.png')) as got, Image.open(PUBLIC/(stem+'.png')) as expected:
                require(got.size == expected.size and got.convert('RGB').tobytes() == expected.convert('RGB').tobytes(),
                        f'{stem} differs. Check source data, fonts and tool versions.')
            print(f'{stem} matches the published preview.')


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--compare', action='store_true', help='Compare local print renders to the reviewed preview pixels')
    args = cli.parse_args()
    expected = {stem+'.png' for stem, _ in RASTERS.values()} | VECTORS
    require({p.name for p in PUBLIC.iterdir()} == expected, 'Review the preview file list')
    for name in sorted(expected):
        path = PUBLIC / name
        require(not path.is_symlink() and path.is_file(), f'Unexpected link or folder at {name}')
        if name in VECTORS:
            check_svg(path)
        else:
            check_png(path)
    with (ROOT / 'art' / 'geo' / 'positions.csv').open(encoding='utf8', newline='') as src:
        rows = list(csv.reader(src))
        require(rows[0] == ['country_code','map_x','map_y'] and len(rows) == 65
                and all(len(r) == 3 for r in rows), 'Review map position columns')
    print('Checked preview file list, PNG chunks, SVG references and map columns.')
    if args.compare:
        compare()


if __name__ == '__main__':
    main()
