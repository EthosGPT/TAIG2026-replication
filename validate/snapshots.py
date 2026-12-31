"""Compare rounded numeric tables with fingerprints of the independently frozen reference."""
import hashlib
import json
from pathlib import Path
import pandas as pd
import numpy as np

def fingerprint(table, decimals):
    frame = pd.read_csv(table)
    if frame.isna().any().any():
        raise ValueError('Incomplete reference or output table')
    def fmt(value):
        if isinstance(value, str):
            return value
        if not np.isfinite(value):
            raise ValueError('Nonfinite value')
        return str(int(round(float(value)*10**decimals)))
    rows=[list(frame.columns), *[[fmt(x) for x in row] for row in frame.itertuples(index=False, name=None)]]
    return hashlib.sha256(json.dumps(rows,ensure_ascii=True,separators=(',',':')).encode()).hexdigest()

if __name__=='__main__':
    root=Path(__file__).resolve().parents[1]
    reference=json.loads((root/'validate/reference.json').read_text())
    for table, spec in reference.items():
        path=root/'results'/table
        if fingerprint(path,spec['decimals'])!=spec['hash']:
            raise ValueError('Rounded values, labels or row ordering differ for '+table)
        print('Verified',table,spec['rows'],'rows.')
