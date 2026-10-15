#!/usr/bin/env python3
"""Extract source-backed RRDI/HORDI tables; never substitute embedded recommendations."""
import argparse
from collections import defaultdict
import hashlib
import json
import math
from pathlib import Path
import re
import sys

if __package__:
    from .source_utils import SourceStore, clean, table_grid, text, write_csv
else:
    from source_utils import SourceStore, clean, table_grid, text, write_csv

ROOT = Path(__file__).resolve().parents[1]
SOURCE_TABLE = ROOT / 'docs/sri_lanka_fertilizer_sources_table.md'
RRDI = {
    'rrdi_izdz_irrigated': ('irrigated_izdz', 'Intermediate & Dry Zone', 'Irrigated'),
    'rrdi_izdz_rainfed': ('rainfed_izdz', 'Intermediate & Dry Zone', 'Rainfed'),
    'rrdi_wz_irrigated': ('irrigated_wz', 'Wet Zone', 'Irrigated'),
    'rrdi_wz_rainfed': ('rainfed_wz', 'Wet Zone', 'Rainfed'),
}
SOURCES = {k: {'url': f'https://doa.gov.lk/rrdi_fertilizerrecomendation_{v[0]}/',
               'crop': 'Paddy (Rice)', 'zone': v[1], 'water': v[2], 'kind': 'rrdi'}
           for k, v in RRDI.items()}
for crop, slug in [('Tomato', 'tomato'), ('Potato', 'potato'), ('Cabbage', 'cabbage'),
                   ('Brinjal', 'brinjal'), ('Capsicum', 'capsicum'),
                   ('Beetroot', 'beet-root'), ('Cassava', 'cassava')]:
    SOURCES['hordi_' + slug.replace('-', '_')] = {
        'url': f'https://doa.gov.lk/hordi-crop-{slug}/', 'crop': crop, 'kind': 'hordi'}
MATERIALS = ['urea', 'tsp', 'mop', 'znso4']


def quantity(raw):
    if raw in ('', '-', '–', '—'):
        return None
    if not re.fullmatch(r'\d+(?:\.\d+)?', raw):
        raise ValueError('Unrecognized fertilizer quantity: ' + repr(raw))
    return float(raw)


def timing(description, reference):
    """Keep calendar months as months; preserve intervals rather than choose midpoints."""
    result = {'timing_description': description, 'timing_reference': reference,
              'timing_unit': None, 'timing_min': None, 'timing_max': None,
              'timing_days_after_establishment': None}
    value = description.lower().replace('–', '-').replace('—', '-')
    # Repeated application wording (e.g. potato 4, 6 & 8 weeks) is expanded separately.
    match = re.search(r'(\d+(?:\.\d+)?)\s*(?:-\s*(\d+(?:\.\d+)?))?\s*(days?|weeks?|months?)', value)
    if match:
        lo, hi = float(match[1]), float(match[2] or match[1])
        unit = match[3].rstrip('s')
        if 'before' in value:
            lo, hi = -hi, -lo
        if hi < lo:
            raise ValueError('Reversed timing interval')
        result.update(timing_unit=unit, timing_min=lo, timing_max=hi)
        if unit in ('day', 'week') and lo == hi and reference == 'establishment':
            result['timing_days_after_establishment'] = lo * (7 if unit == 'week' else 1)
    return result


def expand_timing(label):
    match = re.search(r'(\d+(?:\s*,\s*\d+)*\s*&\s*\d+)\s*(weeks?)', label, re.I)
    if not match:
        return [label]
    return [label[:match.start()] + n + ' ' + match[2] + label[match.end():]
            for n in re.findall(r'\d+', match[1])]


def fertilizer_tables(document):
    found = []
    for index, table in enumerate(document.find_all('table'), 1):
        if table.find('table'):
            continue
        grid = table_grid(table)
        if not grid:
            continue
        head = ' '.join(grid[0]).lower().replace('.', '')
        if all(name in head for name in ('urea', 'tsp', 'mop')):
            found.append((index, table, grid))
    if not found:
        raise ValueError('No recognizable fertilizer tables; source layout may have changed')
    return found


def section_text(table):
    heading = table.find_previous(re.compile('^h[1-6]$'))
    if heading is None or 'fertilizer' not in text(heading).lower():
        raise ValueError('Cannot establish fertilizer section context')
    parts = []
    for node in heading.next_elements:
        if getattr(node, 'name', '') and re.fullmatch('h[1-6]', node.name):
            break
        if isinstance(node, str) and node.parent.name not in ('script', 'style'):
            parts.append(str(node))
    return clean(' '.join(parts))


def base_record(source, meta, table_index, scope, section):
    return {'crop_name': source['crop'], 'agro_ecological_zone': source.get('zone'),
            'water_regime': source.get('water'), 'target_district_scope': scope,
            'source_section_text': section, 'source_portal_url': meta['requested_url'],
            'source_institution': 'RRDI' if source['kind'] == 'rrdi' else 'HORDI',
            'source_retrieved_at': meta['retrieved_at'], 'source_sha256': meta['sha256'],
            'source_snapshot': meta['snapshot_file'], 'source_table_index': table_index,
            'source_effective_date': None, 'review_status': 'EXTRACTED_PENDING_REVIEW',
            'scope_status': 'SOURCE_TEXT_REQUIRES_REVIEW'}


def extract(source, document, meta):
    stages, totals = [], []
    for table_index, table, grid in fertilizer_tables(document):
        if source['kind'] == 'rrdi':
            expected_header = ['agegroup', 'time*', 'urea', 'tsp', 'mop', 'zincsulphate']
            actual_header = [re.sub(r'[\s.]', '', x.lower()) for x in grid[0]]
            if actual_header != expected_header or 'kg/ha' not in ''.join(grid[1]).lower():
                raise ValueError('RRDI column order or units changed')
            marker = table.find_previous('p', string=lambda s: s and 'Districts and areas applicable' in s)
            if marker is None:
                # Some pages wrap the marker in a span/strong element.
                marker = next((p for p in table.find_all_previous('p')
                               if 'districts and areas applicable' in text(p).lower()), None)
            if marker is None:
                raise ValueError('Missing RRDI geographic scope')
            scope_parts = []
            for node in marker.next_elements:
                if node is table:
                    break
                if getattr(node, 'name', None) == 'p' and node is not marker:
                    scope_parts.append(text(node))
            scope = clean(' '.join(scope_parts))
            if not scope:
                raise ValueError('Empty RRDI geographic scope')
            footnote = table.find_next('p')
            if footnote is None or 'establishment' not in text(footnote).lower():
                raise ValueError('Missing establishment reference')
            context = scope + ' | ' + text(footnote)
            base = base_record(source, meta, table_index, scope, context)
            age = None
            for row_no, row in enumerate(grid[2:], 3):
                if len(row) != 6:
                    raise ValueError('RRDI row width changed')
                if row[0].lower() == 'total':
                    if age is None:
                        raise ValueError('Total without age group')
                    row_base = dict(base, variety_lifespan=age,
                                    package_id=f'{source["id"]}-{age}-{meta["sha256"][:12]}')
                    totals.append(dict(row_base, total_origin='PUBLISHED', source_row_index=row_no,
                                       **{m+'_kg_per_ha': quantity(v) for m, v in zip(MATERIALS, row[2:])}))
                    continue
                age = row[0]
                if not re.fullmatch(r'For\s+[\d /]+Month', age, re.I):
                    raise ValueError('Unknown RRDI age group: ' + age)
                record = dict(base, variety_lifespan=age,
                              package_id=f'{source["id"]}-{age}-{meta["sha256"][:12]}',
                              application_stage=row[1], source_row_index=row_no,
                              source_row_json=json.dumps(row, ensure_ascii=False),
                              **timing(row[1], 'establishment'))
                for material, raw in zip(MATERIALS, row[2:]):
                    record[material+'_source_cell'] = raw
                    record[material+'_kg_per_ha'] = quantity(raw)
                stages.append(record)
        else:
            context = section_text(table)
            prev = table.find_previous(['p', 'h2', 'h3'])
            scope = text(prev) if prev else ''
            base = base_record(source, meta, table_index, scope, context)
            package = f'{source["id"]}-table-{table_index}-{meta["sha256"][:12]}'
            header = ' '.join(grid[0]).lower()
            if 'kg/ha' not in header.replace(' ', ''):
                raise ValueError('Missing kg/ha units')
            if len(grid[0]) != 4 or not all(
                    material in grid[0][i + 1].lower().replace('.', '')
                    for i, material in enumerate(MATERIALS[:3])):
                raise ValueError('HORDI nutrient column order changed')
            for row_no, row in enumerate(grid[1:], 2):
                if not any(row):
                    continue
                if len(row) != 4:
                    raise ValueError('HORDI row width changed')
                if not row[0]:
                    raise ValueError('Missing HORDI application timing')
                values = {m+'_kg_per_ha': quantity(v) for m, v in zip(MATERIALS[:3], row[1:])}
                for label in expand_timing(row[0]):
                    stages.append(dict(base, package_id=package, variety_lifespan=None,
                                       application_stage=label, source_row_index=row_no,
                                       source_row_json=json.dumps(row, ensure_ascii=False),
                                       **{m+'_source_cell': v for m, v in zip(MATERIALS[:3], row[1:])},
                                       **values, znso4_kg_per_ha=None,
                                       **timing(label, 'planting' if 'plant' in label.lower() else 'UNSPECIFIED')))
    if not stages:
        raise ValueError('No application stages extracted')
    return stages, totals


def validate_totals(stages, published):
    groups = defaultdict(list)
    for row in stages:
        groups[row['package_id']].append(row)
    published_ids_list = [r['package_id'] for r in published]
    if len(published_ids_list) != len(set(published_ids_list)):
        raise ValueError('Duplicate published package totals')
    for key, rows in groups.items():
        if rows[0]['source_institution'] == 'RRDI' and key not in published_ids_list:
            raise ValueError('Missing published RRDI total: ' + key)
        event_keys = [(r['source_row_index'], r['application_stage']) for r in rows]
        if len(event_keys) != len(set(event_keys)):
            raise ValueError('Duplicate application event: ' + key)
    checks = []
    for total in published:
        rows = groups[total['package_id']]
        for m in MATERIALS:
            values = [r[m+'_kg_per_ha'] for r in rows]
            numeric_sum = sum(v for v in values if v is not None)
            expected = total[m+'_kg_per_ha']
            missing = sum(v is None for v in values)
            matches = expected is not None and math.isclose(numeric_sum, expected, abs_tol=1e-8)
            if expected is not None and not matches and (numeric_sum > expected or not missing):
                raise ValueError(f'Published total mismatch: {total["package_id"]} {m}')
            status = ('TOTAL_UNKNOWN' if expected is None else
                      'NUMERIC_CELLS_RECONCILE' if matches else 'UNRESOLVED_MISSING_CELLS')
            if status == 'UNRESOLVED_MISSING_CELLS':
                total['review_status'] = 'UNRESOLVED_SOURCE_DATA'
                for row in rows:
                    row['review_status'] = 'UNRESOLVED_SOURCE_DATA'
            checks.append({'package_id': total['package_id'], 'material': m,
                           'published_total': expected, 'sum_of_numeric_cells': numeric_sum,
                           'unknown_cells': missing, 'status': status})
    # Derived HORDI totals remain unknown if any stage cell is undocumented.
    published_ids = {r['package_id'] for r in published}
    totals = list(published)
    for key, rows in groups.items():
        if key in published_ids:
            continue
        total = {k: v for k, v in rows[0].items() if k in (
            'package_id', 'crop_name', 'target_district_scope', 'source_portal_url',
            'source_sha256', 'source_retrieved_at', 'review_status', 'source_section_text')}
        total['total_origin'] = 'DERIVED_STRICT_NULLS'
        for m in MATERIALS:
            values = [r[m+'_kg_per_ha'] for r in rows]
            total[m+'_kg_per_ha'] = None if any(v is None for v in values) else sum(values)
        totals.append(total)
    return totals, checks


def run_pipeline(output_dir, raw_dir, selected=None, offline=False):
    selected = selected or list(SOURCES)
    store = SourceStore(raw_dir, offline=offline)
    stages, published, manifest = [], [], []
    source_doc = SOURCE_TABLE.read_text()
    for key in selected:
        source = dict(SOURCES[key], id=key)
        if source['url'] not in source_doc:
            raise ValueError('Source missing from documented register: ' + source['url'])
        print('Extracting ' + key, flush=True)
        document, meta = store.get(key, source['url'])
        rows, totals = extract(source, document, meta)
        stages.extend(rows)
        published.extend(totals)
        manifest.append(dict(meta, source_id=key, stages=len(rows)))
    totals, checks = validate_totals(stages, published)
    for row in stages:
        for m in MATERIALS:
            kg = row[m+'_kg_per_ha']
            row[m+'_kg_per_acre'] = None if kg is None else round(kg / 2.47105, 6)
    output = Path(output_dir)
    output.mkdir(parents=True, exist_ok=True)
    write_csv(output / 'sri_lanka_fertilizer_recommendation_dataset.csv', stages)
    (output / 'sri_lanka_fertilizer_recommendation_dataset.json').write_text(
        json.dumps(stages, indent=2, ensure_ascii=False, allow_nan=False) + '\n')
    write_csv(output / 'sri_lanka_fertilizer_season_totals.csv', totals)
    report = {'status': 'EXTRACTED_PENDING_REVIEW', 'stage_rows': len(stages),
              'packages': len(totals), 'sources': manifest, 'total_checks': checks,
              'limitations': ['Blank/dash quantities remain null; numeric sums do not establish blank=zero.',
                             'Geographic scope and prose exceptions require human review before lookup.',
                             'Prose-only exceptions (including Badulla tomato) are retained in section text, not synthesized into packages.',
                             'No soil threshold, manure or lime dataset is generated from unsupported claims.',
                             'Source effective dates and reuse permissions need review; retrieval time is not an effective date.']}
    (output / 'validation_report.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'Wrote {len(stages)} stages, {len(totals)} packages to {output}')
    return report


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output_dir', '--output-dir', default=str(ROOT / 'datasets/draft'))
    parser.add_argument('--raw-dir', default=str(ROOT / 'datasets/raw'))
    parser.add_argument('--sources', nargs='+', choices=list(SOURCES))
    parser.add_argument('--offline', action='store_true', help='Use checksum-verified saved HTML only')
    args = parser.parse_args()
    try:
        run_pipeline(args.output_dir, args.raw_dir, args.sources, args.offline)
    except Exception as exc:
        print(f'Extraction failed; no embedded fallback: {exc}', file=sys.stderr)
        return 1
    return 0


if __name__ == '__main__':
    sys.exit(main())
