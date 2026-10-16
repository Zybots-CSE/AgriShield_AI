#!/usr/bin/env python3
"""Discover NRMC's actual dropdown URLs; crawl a bounded selection of GN lists."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
from urllib.parse import quote, urljoin, urlsplit

if __package__:
    from .source_utils import SourceStore, table_grid, text, write_csv
else:
    from source_utils import SourceStore, table_grid, text, write_csv

BASE_URL = 'https://csrforgnd.doa.gov.lk/'
ROOT = Path(__file__).resolve().parents[1]
SELECTORS = {'aer': 'site1', 'asc': 'site2', 'district': 'site3'}


def discover(document):
    options = []
    for kind, selector in SELECTORS.items():
        select = document.find('select', id=selector)
        if select is None:
            raise ValueError('Missing portal selector: ' + selector)
        for option in select.find_all('option'):
            value = option.get('value', '')
            if not value:
                continue
            url = urljoin(BASE_URL, value)
            if urlsplit(url).hostname != urlsplit(BASE_URL).hostname or urlsplit(url).scheme != 'https':
                raise ValueError('Unexpected portal option URL')
            # Preserve the source's query values (including trailing spaces).
            url = quote(url, safe=':/?=&%')
            options.append({'kind': kind, 'label': text(option), 'url': url})
    if not options:
        raise ValueError('Portal returned no selectable records')
    return options


def extract_gn_tables(document, option, meta):
    """Export actual table headers/cells; do not infer absent AER/ASC relationships."""
    records = []
    for index, table in enumerate(document.find_all('table'), 1):
        if table.find('table'):
            continue
        grid = table_grid(table)
        if len(grid) < 2:
            continue
        header_index = None
        for ri, row in enumerate(grid[:5]):
            combined = ' '.join(row).lower()
            if ('grama' in combined or re.search(r'\bg\.?n\.?\b', combined)) and ('code' in combined or 'name' in combined):
                header_index = ri
                break
        if header_index is None:
            continue
        headers = grid[header_index]
        if not all(headers) or len(set(headers)) != len(headers):
            raise ValueError('Ambiguous GN table headers')
        html_rows = [r for r in table.find_all('tr') if r.find_parent('table') is table]
        for row_index, row in enumerate(grid[header_index + 1:], header_index + 2):
            if not any(row):
                continue
            if len(row) != len(headers):
                raise ValueError('GN table row width changed')
            links = []
            source_cells = html_rows[row_index - 1].find_all(['th', 'td'], recursive=False)
            for anchor in html_rows[row_index - 1].find_all('a', href=True):
                target = urljoin(option['url'], anchor['href'])
                if urlsplit(target).scheme in ('http', 'https'):
                    cell = anchor.find_parent(['th', 'td'])
                    column = next((headers[i] for i, c in enumerate(source_cells)
                                   if c is cell and i < len(headers)), None)
                    links.append({'column': column, 'label': text(anchor), 'url': target})
            records.append({'query_kind': option['kind'], 'query_label': option['label'],
                            'source_url': option['url'], 'source_sha256': meta['sha256'],
                            'source_retrieved_at': meta['retrieved_at'],
                            'source_table_index': index, 'source_row_index': row_index,
                            'review_status': 'EXTRACTED_PENDING_REVIEW',
                            'cells': dict(zip(headers, row)), 'links': links})
    if not records:
        raise ValueError('No recognizable GN result table. Snapshot saved; inspect portal layout.')
    # Do not silently claim completeness if the portal introduces pagination.
    for anchor in document.find_all('a', href=True):
        if re.search(r'\b(next|last)\b', text(anchor), re.I) or re.search(r'[?&](page|offset)=', anchor['href']):
            raise ValueError('Pagination detected; completeness requires a pagination adapter')
    return records


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--raw-dir', default=str(ROOT / 'datasets/gn/raw'))
    parser.add_argument('--output-dir', default=str(ROOT / 'datasets/gn/draft'))
    parser.add_argument('--kind', choices=list(SELECTORS), default='district')
    parser.add_argument('--label', help='Exact label discovered in portal_options.json')
    parser.add_argument('--limit', type=int, default=1, help='Maximum query pages (default: 1)')
    parser.add_argument('--discover-only', action='store_true')
    parser.add_argument('--offline', action='store_true')
    args = parser.parse_args()
    if args.limit < 1:
        parser.error('--limit must be positive')
    output = Path(args.output_dir)
    output.mkdir(parents=True, exist_ok=True)
    store = SourceStore(args.raw_dir, offline=args.offline, delay=1.5)
    try:
        document, home_meta = store.get('portal', BASE_URL)
        options = discover(document)
        (output / 'portal_options.json').write_text(json.dumps(options, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        if args.discover_only:
            print(f'Discovered {len(options)} query options; no GN mappings claimed.')
            return 0
        selected = [o for o in options if o['kind'] == args.kind
                    and (args.label is None or o['label'] == args.label)][:args.limit]
        if not selected:
            raise ValueError('No matching portal option')
        records, manifests = [], [home_meta]
        for option in selected:
            key = 'query_' + hashlib.sha256(option['url'].encode()).hexdigest()[:20]
            document, meta = store.get(key, option['url'])
            rows = extract_gn_tables(document, option, meta)
            records.extend(rows)
            manifests.append(meta)
        (output / 'gn_records.json').write_text(json.dumps(records, ensure_ascii=False, indent=2) + '\n', encoding='utf-8')
        write_csv(output / 'gn_records.csv', [dict(r, cells=json.dumps(r['cells'], ensure_ascii=False),
                                                 links=json.dumps(r['links'], ensure_ascii=False)) for r in records])
        (output / 'validation_report.json').write_text(json.dumps({
            'status': 'EXTRACTED_PENDING_REVIEW', 'query_pages': len(selected),
            'rows': len(records), 'sources': manifests,
            'coverage': 'Selected list pages only; not a verified national hierarchy. Detail pages are not crawled.'}, indent=2) + '\n', encoding='utf-8')
        print(f'Extracted {len(records)} source rows from {len(selected)} query pages')
        return 0
    except Exception as exc:
        print('GN extraction failed: ' + str(exc), file=sys.stderr)
        return 1


if __name__ == '__main__':
    sys.exit(main())
