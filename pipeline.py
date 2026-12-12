"""Validated food-access analysis. Python 3.10+, standard library only.

Use --demo explicitly, or supply --data-dir and --manifest. No silent fallback.
"""
import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import random

COUNTIES = dict(zip(['09001','09003','09005','09007','09009','09011','09013','09015'],
                    ['Fairfield','Hartford','Litchfield','Middlesex','New Haven','New London','Tolland','Windham']))
FILES = ['food_access_research_atlas.csv','map_the_meal_gap.csv','acs_ct_demographics.csv']

def number(value, field, low=0, high=None):
    try:
        result = float(value)
    except (ValueError, TypeError):
        raise ValueError(f'{field}: expected a number, got {value!r}') from None
    if not math.isfinite(result) or result < low or (high is not None and result > high):
        raise ValueError(f'{field}: out of range: {value!r}')
    return result

def fips(value, length):
    value = str(value).strip()
    if not value.isdigit() or len(value) > length:
        raise ValueError(f'Invalid {length}-digit FIPS: {value!r}')
    return value.zfill(length)

def unique(rows, key):
    if len({r[key] for r in rows}) != len(rows):
        raise ValueError(f'Duplicate {key}; join would multiply records')

def validate(tracts, meals, acs):
    cleaned = []
    for row in tracts:
        code = fips(row['CensusTract'], 11)
        if not code.startswith('09'):
            continue
        if code[:5] not in COUNTIES:
            raise ValueError('Expected legacy Connecticut counties / 2010 tract geography; planning-region data require a crosswalk')
        pop = number(row['POP2010'], 'POP2010', 1)
        lila = number(row['LILATracts_1And10'], 'LILATracts_1And10', 0, 1)
        if not pop.is_integer() or lila not in (0, 1):
            raise ValueError('Population must be an integer and LILA must be binary')
        cleaned.append(dict(tract_fips=code, county_fips=code[:5], population=int(pop),
                            median_family_income=number(row['MedianFamilyIncome'], 'MedianFamilyIncome', 1),
                            poverty_pct=number(row['PovertyRate'], 'PovertyRate', 0, 100), lila=int(lila)))
    if not cleaned:
        raise ValueError('No Connecticut tracts found')
    unique(cleaned, 'tract_fips')
    county_inputs = []
    for rows, fields in [(meals, ['food_insecurity_rate']), (acs, ['pct_no_vehicle','pct_snap_recipients'])]:
        result = []
        for row in rows:
            code = fips(row['FIPS'], 5)
            if not code.startswith('09'):
                continue
            if code not in COUNTIES:
                raise ValueError('County geography mismatch; planning-region FIPS cannot be joined to legacy counties')
            result.append(dict(county_fips=code, **{k:number(row[k], k, 0, 100) for k in fields}))
        unique(result, 'county_fips')
        codes = {r['county_fips'] for r in cleaned}
        if codes != {r['county_fips'] for r in result}:
            raise ValueError('County coverage differs across inputs; no partial or silent joins allowed')
        county_inputs.append({r['county_fips']:r for r in result})
    return cleaned, *county_inputs

def aggregate(tracts, meals, acs):
    counties = []
    for code in sorted({r['county_fips'] for r in tracts}):
        rows = [r for r in tracts if r['county_fips'] == code]
        pop = sum(r['population'] for r in rows)
        counties.append(dict(county_fips=code, county_name=COUNTIES[code], n_tracts=len(rows), population=pop,
            lila_tract_pct=round(100*sum(r['lila'] for r in rows)/len(rows), 3),
            population_in_lila_tracts_pct=round(100*sum(r['population']*r['lila'] for r in rows)/pop, 3),
            population_weighted_mean_tract_income=round(sum(r['median_family_income']*r['population'] for r in rows)/pop, 2),
            poverty_pct=round(sum(r['poverty_pct']*r['population'] for r in rows)/pop, 3),
            food_insecurity_rate=meals[code]['food_insecurity_rate'],
            pct_no_vehicle=acs[code]['pct_no_vehicle'], pct_snap_recipients=acs[code]['pct_snap_recipients']))
    # Descriptive tract groups, not household/racial food-insecurity estimates.
    groups = []
    for label, lo, hi in [('Below $40k',0,40000),('$40k–$70k',40000,70000),('$70k and above',70000,math.inf)]:
        rows = [r for r in tracts if lo <= r['median_family_income'] < hi]
        groups.append(dict(income_group=label, n_tracts=len(rows), lila_tract_pct=round(100*sum(r['lila'] for r in rows)/len(rows), 3) if rows else None))
    return counties, groups

def demo_inputs(seed=42):
    rng = random.Random(seed)
    tracts, meals, acs = [], [], []
    for i, code in enumerate(COUNTIES):
        meals.append(dict(FIPS=code, food_insecurity_rate=round(rng.uniform(7,18), 1)))
        acs.append(dict(FIPS=code, pct_no_vehicle=round(rng.uniform(4,22), 1), pct_snap_recipients=round(rng.uniform(5,21), 1)))
        for j in range(12):
            income = rng.randrange(25000,110001,500)
            poverty = round(rng.uniform(3,34), 1)
            tracts.append(dict(CensusTract=code+str(j+1).zfill(6), POP2010=rng.randrange(800,6000),
                MedianFamilyIncome=income, PovertyRate=poverty,
                LILATracts_1And10=int(income < 50000 and rng.random() < 0.7)))
    return tracts, meals, acs

def read_csv(path):
    with path.open(encoding='utf-8-sig', newline='') as handle:
        return list(csv.DictReader(handle))

def write_csv(path, rows):
    with path.open('w',encoding='utf-8',newline='') as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0]))
        writer.writeheader(); writer.writerows(rows)

def run(out, data_dir=None, manifest=None):
    out = Path(out); out.mkdir(parents=True,exist_ok=True)
    if data_dir is None:
        raw = demo_inputs()
        provenance = dict(mode='synthetic-demo', seed=42, geography='CT legacy counties / simulated 2010 tract IDs',
                          warning='Synthetic demonstration only. No observed Connecticut findings or historical project outcomes.',
                          sources=[dict(file=n, origin='Generated by demo_inputs(seed=42)') for n in FILES])
    else:
        if manifest is None:
            raise ValueError('Real inputs require --manifest with geography, years, sources and units')
        provenance = json.loads(Path(manifest).read_text(encoding='utf-8-sig'))
        if provenance.get('geography') != 'CT-legacy-counties-2010-tracts' or provenance.get('rate_units') != 'percent':
            raise ValueError('Manifest must declare compatible legacy geography and percent units')
        sources = provenance.get('sources', [])
        if len(sources) != 3 or {s.get('file') for s in sources} != set(FILES) or any(not str(s.get('url','')).startswith(('https://','http://')) or not str(s.get('year','')).isdigit() or len(str(s.get('year',''))) != 4 for s in sources):
            raise ValueError('Manifest needs each of the three filenames, source URL, and reference year')
        raw = [read_csv(Path(data_dir)/n) for n in FILES]
        provenance['mode'] = 'user-supplied'
        provenance['warning'] = 'User-supplied data; source declarations are recorded, not independently authenticated. Compare reference years before interpreting.'
        provenance['sha256'] = {n:hashlib.sha256((Path(data_dir)/n).read_bytes()).hexdigest() for n in FILES}
    tracts, meals, acs = validate(*raw)
    counties, groups = aggregate(tracts, meals, acs)
    payload = dict(provenance=provenance, counties=counties, income_groups=groups,
                   quality=dict(tracts=len(tracts), counties=len(counties), duplicate_tracts=0, missing_county_joins=0, invalid_numeric_values=0))
    write_csv(out/'tracts.csv', tracts); write_csv(out/'counties.csv', counties); write_csv(out/'income_groups.csv', groups)
    (out/'dashboard.json').write_text(json.dumps(payload,indent=2,ensure_ascii=False)+'\n', encoding='utf-8')
    (out/'provenance.json').write_text(json.dumps(provenance,indent=2)+'\n',encoding='utf-8')
    return payload

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group(required=True)
    group.add_argument('--demo',action='store_true'); group.add_argument('--data-dir',type=Path)
    parser.add_argument('--manifest',type=Path); parser.add_argument('--out',type=Path,default=Path('output'))
    args=parser.parse_args()
    try:
        data=run(args.out, args.data_dir, args.manifest)
    except (ValueError, KeyError, OSError, csv.Error) as exc:
        parser.exit(2, f'Input validation failed: {exc}\n')
    print(f"Built {data['quality']['tracts']} tracts / {data['quality']['counties']} counties; mode={data['provenance']['mode']}")

if __name__=='__main__': main()
