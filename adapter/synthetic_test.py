"""Offline test using invented observations, never collected survey answers or API calls."""
import csv
import io
import json
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from zipfile import ZipFile
from rebuild_pairs import WIDTH, MODELS

HERE = Path(__file__).resolve().parent

def run(script, *args):
    subprocess.run([sys.executable, '-B', str(HERE / script), *args], check=True)

def test(folder):
    countries, runs, survey, means, pairs = [folder / f for f in
        ('countries.csv', 'runs.csv', 'survey.zip', 'means.csv', 'pairs.csv')]
    countries.write_text('country_code,country\n999,Example\n', encoding='utf8')
    text = io.StringIO()
    w = csv.writer(text)
    w.writerow(['S007','B_COUNTRY','W_WEIGHT',*WIDTH])
    w.writerow(['test01',999,1,*([1]*len(WIDTH))])
    w.writerow(['test02',999,3,*WIDTH.values()])
    with ZipFile(survey,'w') as z:
        z.writestr('synthetic.csv',text.getvalue())
    with runs.open('w',newline='',encoding='utf8') as f:
        w = csv.writer(f)
        w.writerow(['model','country_code','question_id','generation','probabilities'])
        for m in MODELS:
            for q,n in WIDTH.items():
                for g in range(1,6):
                    v = [0.]*n
                    v[0],v[-1] = (0.25,0.75) if m==MODELS[0] else (0.5,0.5)
                    w.writerow([m,999,q,g,json.dumps(v)])
    run('mean_vectors.py','--countries',countries,'--runs',runs,'--output',means)
    run('rebuild_pairs.py','--countries',countries,'--wvs-zip',survey,'--means',means,'--output',pairs)
    with pairs.open(encoding='utf8') as handle:
        rows = list(csv.DictReader(handle))
    if len(rows)!=12:
        raise ValueError('Wrong row count')
    for r in rows:
        expected = 0 if r['model']==MODELS[0] else 0.25
        if any(abs(float(r[k])-expected)>1e-12 for k in ('TVD','W1')):
            raise ValueError('Expected a perfect match or a quarter-share difference')
        human = 0.25 if r['question_id'] in ('Q57','Q106') else 0.75
        if abs(float(r['human_directed'])-human)>1e-12:
            raise ValueError('Check score orientation')
    print('PASS. 12 artificial comparisons. Temporary inputs and outputs will be deleted.')

if __name__=='__main__':
    with TemporaryDirectory() as t:
        test(Path(t))
