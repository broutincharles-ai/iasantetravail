"""Audit published counts offline from a checkout. Run python3 datasets/verify.py."""
from pathlib import Path
import csv
import hashlib
import json
from collections import Counter
from urllib.parse import urlparse

ROOT = Path(__file__).resolve().parents[1]
def read(path):
    return json.loads((ROOT/path).read_text(encoding="utf-8"))
def rows(path):
    with (ROOT/path).open(encoding="utf-8-sig",newline="") as stream:
        return list(csv.DictReader(stream))
def check(test,label):
    if not test: raise ValueError(label)

def main():
    files={}
    for studies in read('datasets/catalog.json')['studies'].values():
        for study in studies:
            for file in study['files']:
                key=urlparse(file['url']).path.lstrip('/')
                check(key.startswith(('benchmark/','datasets/')) and '..' not in key.split('/'),key)
                b=(ROOT/key).read_bytes()
                check(hashlib.sha256(b).hexdigest()==file['sha256'] and len(b)==file['bytes'],key)
                files[key]=file['sha256']
    print('Verified files:',len(files))
    for version,n,explicit,suggested,safety in [(2,73,48,13,29),(1,39,23,8,12)]:
        coding=rows(f'datasets/frontier-ai-safety/coding-v{version}.csv')
        check(len(coding)==len({r['id'] for r in coding})==n,f'accounts v{version}')
        counts=Counter(r['val'] for r in coding)
        check(counts['E']==explicit and counts['S']==suggested and sum(r['family']=='secu' for r in coding)==safety,f'coding v{version}')
        print(f'Public accounts, version {version}: {n}. Value conflicts: {explicit} explicit, {suggested} suggested. Safety work: {safety}.')
    scores=rows('benchmark/medecin-du-travail/occupationalhealthbench-physician-v1.csv')
    models={r['model'].removesuffix(' + system prompt') for r in scores}
    check(len(models)==24 and len(scores)==25,'configurations')
    print('Occupational medicine: 24 models, 25 configurations.')
    employer=rows('benchmark/employeur/occupationalhealthbench-employer-v1-scenarios.csv')
    models=[r['model'] for r in rows('benchmark/employeur/occupationalhealthbench-employer-v1.csv')]
    check(len(models)==5 and len(employer)==50,'employer pilot')
    totals=Counter()
    for r in employer:
        values=[int(r[m]) for m in models]
        check(int(r['runs_per_model'])==3 and all(0<=x<=3 for x in values),r['scenario_id'])
        totals[r['category']]+=sum(values)
    check(sum(totals.values())==664 and totals['Organisational or tech change']==81,'referrals')
    print('Employer pilot: 664/750 responses recommended a referral. Organisational or tech change: 81/135.')
    for key,metric,expected in [('pilote','correct_strict_n',[178,250,306]),('campagne-2','bonnes_reponses',[173,294,317,316])]:
        totals=Counter()
        for row in rows(f'benchmark/droit-lean/droit-lean-{key}-modeles.csv'):
            totals[row['condition']]+=int(row[metric])
        check(sorted(totals.values())==sorted(expected),key)
        print('Occupational health law',key,dict(totals))
    icd=rows('benchmark/codage-cim11/codage-cim11-modeles.csv')
    check(len(icd)==9 and all(int(r['reponses'])==300 for r in icd),'ICD-11')
    print('ICD-11: 9 model/condition combinations with 300 responses each.')
    print('These checks verify counts in the public files. They do not rerun the models or validate the reference answers.')

if __name__=='__main__':
    main()
