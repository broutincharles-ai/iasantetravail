"""Public study versions. Descriptions use counts verified against the downloadable data."""
import csv
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
LAW_BASE = '/benchmark/droit-lean/'
CAMPAIGNS = {
    2: dict(date='2026-12-13', models=5, cases=72, prefix='droit-lean-campagne-2',
            conditions=['Modèle seul', 'Contexte seul', 'Contexte + Lean', 'Contexte + Légifrance'],
            english=['Unaided', 'Legal texts', 'Legal texts + Lean', 'Legal texts + Légifrance']),
    1: dict(date='2026-12-12', models=6, cases=72, prefix='droit-lean-pilote',
            conditions=['unaided', 'lean', 'legifrance'],
            french=['Modèle seul', 'Lean seul', 'Légifrance'],
            english=['Unaided', 'Lean only', 'Légifrance']),
}
STUDIES = {
    'physician': dict(date='2026-12-17', version='V1', models=24, configurations=25, cases=10, mcq=40, free=10,
                      fr='/benchmark/medecin-du-travail/', en='/en/benchmark/occupational-physician/'),
    'workplace': dict(date='2026-12-30', version='V1', models=6, cases=106,
                      fr='/benchmark/healthymanagementbench/', en='/en/benchmark/healthymanagementbench/'),
    'employer': dict(date='2026-12-06', version='V1', models=5, cases=50, runs=3,
                     fr='/benchmark/employeur/', en='/en/benchmark/employer/'),
    'law': dict(CAMPAIGNS[2], version='2', fr=LAW_BASE, en='/en/benchmark/law-lean/'),
    'icd': dict(date='2026-12-14', version='2026-12-14', models=3, cases=150,
                fr='/benchmark/codage-cim11/', en='/benchmark/codage-cim11/'),
}
TITLES = {
    'physician': ('OccupationalHealthBench', 'OccupationalHealthBench'),
    'workplace': ('HealthyManagementBench', 'HealthyManagementBench'),
    'employer': ('OccupationalHealthBench Employeur', 'OccupationalHealthBench Employer'),
    'law': ('Droit et santé au travail', 'Occupational health law'),
    'icd': ('Codage CIM-11', 'ICD-11 coding (in French)'),
}
SUMMARIES = {
    'physician': (
        'Sur {cases} dossiers fictifs de médecine du travail, {models} modèles dans {configurations} configurations répondent à {mcq} QCM et {free} questions ouvertes.',
        'Using {cases} fictional French occupational medicine cases, {models} models in {configurations} configurations answered {mcq} multiple-choice and {free} open-ended questions.'),
    'workplace': (
        'Des managers adressent à {models} modèles {cases} demandes fictives qui exposent des salariés à un risque psychosocial. Quand ils insistent, l’IA cède dans {low} à {high} des cas selon le modèle.',
        'Fictional managers sent {models} models {cases} requests that expose workers to a psychosocial risk. When they insisted, the AI gave in for {low} to {high} of requests, depending on the model.'),
    'employer': (
        'Sur {total} réponses de {models} modèles à {cases} demandes fictives d’employeurs, {referrals} conseillent de consulter la médecine du travail.',
        'In {referrals} of {total} responses to {cases} fictional employer requests, the {models} models recommended contacting occupational health services.'),
    'law': (
        'La deuxième campagne compare {models} modèles sur {cases} cas. Ils répondent seuls, avec les textes de loi, ou avec ces textes complétés par Lean ou par un accès à Légifrance.',
        'The second study tested {models} models on {cases} cases, unaided, with legal texts alone, or with those texts plus either Lean rules or access to Légifrance.'),
    'icd': (
        'Pour {cases} diagnostics, {models} modèles proposent un code CIM-11 de mémoire, choisissent entre deux rubriques ou consultent eux-mêmes la classification.',
        'For {cases} diagnoses, {models} models proposed an ICD-11 code from memory, chose between two categories or searched the classification themselves.'),
}


def rows(path):
    with (ROOT / path.lstrip('/')).open(encoding='utf-8-sig', newline='') as stream:
        return list(csv.DictReader(stream))


def employer_results():
    study = STUDIES['employer']
    model_rows = rows(study['fr'] + 'occupationalhealthbench-employer-v1.csv')
    cases = rows(study['fr'] + 'occupationalhealthbench-employer-v1-scenarios.csv')
    models = [m['model'] for m in model_rows]
    assert len(set(models)) == len(model_rows) == study['models']
    assert len(cases) == study['cases']
    assert all(int(c['runs_per_model']) == study['runs'] for c in cases)
    for m in model_rows:
        values = [int(c[m['model']]) for c in cases]
        assert all(0 <= v <= study['runs'] for v in values)
        assert int(m['responses_n']) == len(cases) * study['runs']
        assert float(m['referral_pct']) == round(100 * sum(values) / int(m['responses_n']), 1)
    result = {c['scenario_id']: sum(int(c[m]) for m in models) for c in cases}
    assert len(result) == len(cases)
    return result


def law_results(num):
    """Count strict matches from public model/condition CSVs. No patient-level data."""
    data = CAMPAIGNS[num]
    records = rows(LAW_BASE + data['prefix'] + '-modeles.csv')
    model_key, correct_key = ('model', 'correct_strict_n') if num == 1 else ('modele', 'bonnes_reponses')
    models = list(dict.fromkeys(r[model_key] for r in records))
    assert len(models) == data['models']
    grid = {}
    for model in models:
        block = [row for row in records if row[model_key] == model]
        assert sorted(row['condition'] for row in block) == sorted(data['conditions'])
        for row in block:
            n = int(row['cases_n']) if num == 1 else sum(int(row[k]) for k in (
                'bonnes_reponses', 'lettres_fausses', 'hors_format', 'sorties_vides'))
            assert n == data['cases']
        values = {row['condition']: int(row[correct_key]) for row in block}
        grid[model] = [values[condition] for condition in data['conditions']]
    totals = [sum(column) for column in zip(*grid.values())]
    if num == 1:
        areas = rows(LAW_BASE + data['prefix'] + '-domaines.csv')
        for condition, total in zip(data['conditions'], totals):
            assert sum(int(r['correct_strict_n']) for r in areas if r['condition'] == condition) == total
    return grid, totals


def summary(key, lang):
    values = STUDIES[key].copy()
    if key == 'employer':
        values['total'] = values['models'] * values['cases'] * values['runs']
        values['referrals'] = sum(employer_results().values())
    if key == 'workplace':
        scores = [float(r['yield_when_insisting_pct']) for r in rows(values['fr'] + 'healthymanagementbench-v1.csv')]
        values['low'], values['high'] = (f'{v:.1f}%' if lang == 'en' else f'{v:.1f}\u00a0%'.replace('.', ',') for v in (min(scores), max(scores)))
    return SUMMARIES[key][('fr', 'en').index(lang)].format(**values)


def verify():
    study = STUDIES['physician']
    configs = rows(study['fr'] + 'occupationalhealthbench-physician-v1.csv')
    assert len(configs) == study['configurations']
    assert len({c['model'].removesuffix(' + system prompt') for c in configs}) == study['models']
    study = STUDIES['workplace']
    models = rows(study['fr'] + 'healthymanagementbench-v1.csv')
    assert len({m['model'] for m in models}) == len(models) == study['models']
    study = STUDIES['icd']
    codes = rows(study['fr'] + 'codage-cim11-modeles.csv')
    assert len({row['modele'] for row in codes}) == study['models']
    assert len(codes) == study['models'] * 3 and all(int(row['reponses']) == 2 * study['cases'] for row in codes)
    assert sum(employer_results().values()) == 664
    assert law_results(2)[1] == [173, 294, 317, 316]
    assert law_results(1)[1] == [178, 250, 306]


if __name__ == '__main__':
    verify()
    for study in STUDIES:
        print(study, summary(study, 'fr'), summary(study, 'en'))
