"""Check the tracked public surface before running anything with real data."""
from pathlib import Path
import csv
import hashlib
import json
import re
import subprocess
import sys
from xml.etree import ElementTree as ET

ROOT=Path(__file__).resolve().parents[1]
def require(ok, message):
    if not ok:
        raise ValueError(message)

def main():
    manifest=(ROOT/'SHA256SUMS').read_text().splitlines()
    files=set()
    for line in manifest:
        expected, path=line.split('  ',1)
        p=ROOT/path
        require(p.resolve().is_relative_to(ROOT) and not p.is_symlink(), 'Unsafe path in manifest')
        require(hashlib.sha256(p.read_bytes()).hexdigest()==expected, 'Changed file: '+path)
        require(path not in files, 'Duplicate '+path)
        files.add(path)
    if (ROOT/'.git').exists():
        tracked=set(subprocess.check_output(['git','ls-files','-z'],cwd=ROOT).decode().strip('\0').split('\0'))
        require(tracked==files|{'SHA256SUMS'},'Unexpected tracked or missing files. Review the public manifest.')
    allowed={'figures/art/geo/positions.csv','input/countries.csv'}
    require({x for x in files if x.endswith('.csv')}==allowed, 'Unexpected public table')
    for p in files:
        require(not p.endswith(('.zip','.bundle','.jsonl','.dta','.sav','.npz','.gz','.parquet','.pem','.env','/policies.json')), 'Review '+p)
    with (ROOT/'input/countries.csv').open(encoding='utf8') as f:
        rows=list(csv.DictReader(f))
        require(len(rows)==64 and len(set(r['country_code'] for r in rows))==64 and
                set(rows[0])=={'country_code','country','cultural_region'},'Invalid roster')
    for file in ROOT.rglob('*.md'):
        if file.relative_to(ROOT).as_posix() not in files:
            continue
        for url in re.findall(r'\]\(([^)]+)\)',file.read_text()):
            name=url.split('#')[0]
            if not name or '://' in name or name.startswith('mailto:'):
                continue
            path=(file.parent/name).resolve().relative_to(ROOT).as_posix()
            require(path in files, 'Unresolved link in '+file.name+': '+url)
    for version in ('hero','hero-mobile'):
        svg=ET.parse(ROOT/'assets/hero'/f'{version}.svg').getroot()
        tags={elem.tag.split('}')[-1] for elem in svg.iter()}
        require({'title','desc','text'}<=tags and not tags.intersection({'script','image','foreignObject'}),'Hero format')
    doc=json.loads((ROOT/'tutorial/EthosGPT-Plot-by-Plot.ipynb').read_text())
    code=[c for c in doc['cells'] if c['cell_type']=='code']
    require(len(code)==41 and all(not c.get('outputs') and c.get('execution_count') is None and
             not c.get('attachments') for c in doc['cells']), 'Reset teaching notebook')
    require('STUDY_PATH = ""' in ''.join(code[0]['source']), 'Default to the synthetic lesson')
    source=(ROOT/'EthosGPT-Lab.html').read_text()
    require('Harbor' in source and 'localCsv' in source and 'connect-src' in source and
            'https://' not in source and 'http://' not in source, 'Inspect simulator data boundary')
    index=json.loads((ROOT/'results-index.json').read_text())['results']
    require([r['result_id'] for r in index]==['R1','R2','R3','R4','R5'],'Evidence index')
    for r in index:
        for k in ('analysis_code','process_code','query_code'):
            require(set(r[k])<=files, 'Missing code for '+r['result_id'])
    subprocess.run([sys.executable,'-B','figures/src/check_previews.py'],cwd=ROOT,check=True)
    print(f'PASS. {len(files)} verified files plus checksum manifest. Only the roster and map positions are public CSVs.')

if __name__=='__main__':
    main()
