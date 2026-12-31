"""Read only approved local prediction files. No network access or request logs."""
from hashlib import sha256
from pathlib import Path
import csv
import json
import numpy as np
from rebuild_pairs import WIDTH, MODELS, require, vector, check_study

COMMIT = '4ce0359ef6b9b6045b1a7f439a407f8429837fd9'
FILES = {
    'gpt-5.5_scores.jsonl': 'cb35dea83bdc08e50d8d79d2760acb3b79e130c5c22e69c80bd7c5568d8ce729',
    'gpt-5.6-sol_scores.jsonl': '3c94ddebb870ded526ac99780c845cd5788c333e5fd34444c1cd0a5cae4d6a28',
}

def mean_vectors(directory, countries, destination):
    """Discard service metadata. Keep category vectors in the original question order."""
    dest=Path(destination)
    with dest.open('x',encoding='utf8',newline='') as stream:
        writer=csv.writer(stream,lineterminator='\n')
        writer.writerow(['model','country_code','question_id','probabilities'])
        for model,(filename,digest) in zip(MODELS,FILES.items()):
            raw=(directory/filename).read_bytes()
            require(sha256(raw).hexdigest()==digest, 'Unexpected archive checksum for '+filename)
            records={}
            for line in raw.splitlines():
                obj=json.loads(line)
                c,q,n=obj['country_code'],obj['question_id'],obj['generation']
                require(obj['status']=='valid' and obj['http_status']==200 and obj['display_name']==model,
                        'Response label or status changed')
                require(c in countries and q in WIDTH and 1<=n<=5 and (c,q,n) not in records,
                        'Unexpected or duplicate response')
                p=obj['official_category_probabilities']
                require(set(p)==set(map(str,range(1,1+WIDTH[q]))), 'Unexpected response categories')
                records[c,q,n]=vector([p[str(i)] for i in range(1,1+WIDTH[q])],q)
            require(len(records)==len(countries)*len(WIDTH)*5, 'Missing observations')
            for c in sorted(countries):
                for q in WIDTH:
                    arr=vector(np.mean([records[c,q,n] for n in range(1,6)],axis=0),q)
                    writer.writerow([model,c,q,json.dumps(arr.tolist(),separators=(',',':'))])
    check_study('means',dest.read_bytes())
