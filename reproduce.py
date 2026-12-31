#!/usr/bin/env python3
"""Rebuild paper tables inside a new local directory outside the public checkout."""
import argparse
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile
from zipfile import ZipFile, ZIP_DEFLATED

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT/'adapter'))
from archive import mean_vectors
from rebuild_pairs import country_list, check_study

TABLES = ['all64','scenarios','floors','items','weights','paths','item_loss_comparisons']

def preflight(args):
    if not __debug__ or os.getenv('PYTHONOPTIMIZE'):
        raise ValueError('Enable Python assertions before running the study.')
    target = args.out.expanduser().resolve()
    if target.is_relative_to(ROOT) or target.exists() or not target.parent.is_dir():
        raise ValueError('Use a NEW directory OUTSIDE the checkout, with an existing parent.')
    if args.paired:
        if args.wvs:
            raise ValueError('Choose either paired scores or WVS plus one model source.')
    elif not args.wvs:
        raise ValueError('--wvs is required with --archive or --means.')
    for file in [args.paired,args.wvs,args.means,args.archive]:
        if file and file.resolve().is_relative_to(ROOT):
            raise ValueError('Keep research inputs outside the source checkout.')
    countries=ROOT/'input/countries.csv'
    for name,file in [('countries',countries),('paired',args.paired),('means',args.means),('wvs_zip',args.wvs)]:
        if file:
            check_study(name,file.read_bytes())
    return target

def run(args):
    target=preflight(args)
    # Deliberately copy source and drawing resources only. Never copy a .git directory.
    target.mkdir(mode=0o700)
    for name in ['src','adapter','validate','figures','assets']:
        shutil.copytree(ROOT/name,target/name,ignore=shutil.ignore_patterns(
            '__pycache__','.git','.env*','*.pyc','*.jsonl','*.zip','*.npz','policies.json','societies.csv'))
    for name in ['input','results']:
        (target/name).mkdir()
    roster=target/'input/countries.csv'
    shutil.copyfile(ROOT/'input/countries.csv',roster)
    paired=target/'input/paired.csv'
    env=dict(os.environ, OPENBLAS_NUM_THREADS='1', OMP_NUM_THREADS='1', MKL_NUM_THREADS='1',
             PYTHONDONTWRITEBYTECODE='1', MPLBACKEND='Agg')
    def step(script,*options):
        print('Running',script,flush=True)
        subprocess.run([sys.executable,'-B',script,*options],cwd=target,env=env,check=True)
    if args.paired:
        shutil.copyfile(args.paired,paired)
    else:
        with tempfile.TemporaryDirectory(dir=target) as tmp:
            means=args.means
            if args.archive:
                means=Path(tmp)/'mean.csv'
                mean_vectors(args.archive,country_list(roster),means)
            step('adapter/rebuild_pairs.py','--countries',roster,'--wvs-zip',args.wvs.resolve(),
                 '--means',means.resolve(),'--output',paired,'--study-check')
    check_study('paired',paired.read_bytes())
    for script in ['validate/audit.py','src/allocations.py','src/transfer.py','src/economy.py']:
        step(script)
    for table in TABLES:
        name=table+'.csv'
        shutil.copyfile(target/'results'/name,target/'input'/name)
    for script in ['validate/check64.py','validate/allocations.py','validate/snapshots.py']:
        step(script)
    step('assets/hero/build_hero.py','results/all64.csv')
    for name in ['hero.svg','hero-mobile.svg']:
        if (target/'assets/hero'/name).read_bytes() != (ROOT/'assets/hero'/name).read_bytes():
            raise ValueError('Hero did not regenerate from the verified counts.')
    if args.figures:
        subprocess.run(['bash','figures/render.sh','--data'],cwd=target,env=env,check=True)
    if args.tutorial_zip:
        with ZipFile(target/'EthosGPT-study.zip','x',compression=ZIP_DEFLATED) as z:
            for name in ['paired.csv','all64.csv','scenarios.csv']:
                z.write(target/'input'/name,arcname=name)
    print('PASS. Private results in',target,'— keep this directory outside Git.')

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--out',type=Path,required=True,help='New local directory outside the checkout')
    cli.add_argument('--wvs',type=Path,help='Authorized Wave 7 v6.0.0 CSV ZIP')
    g=cli.add_mutually_exclusive_group(required=True)
    g.add_argument('--archive',type=Path,help='Local folder with the two original pinned JSONL prediction files')
    g.add_argument('--means',type=Path,help='Local 768-row file of archived mean model vectors')
    g.add_argument('--paired',type=Path,help='Exact previously rebuilt paired.csv, to replay downstream analysis')
    cli.add_argument('--figures',action='store_true',help='Also render all print and gallery figures')
    cli.add_argument('--tutorial-zip',action='store_true',help='Write private inputs for the local notebook')
    run(cli.parse_args())
