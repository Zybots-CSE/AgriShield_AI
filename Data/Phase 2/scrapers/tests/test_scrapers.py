"""Regression checks for source extraction, not agronomic approval."""
import copy
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch

# Ensure scrapers module is importable regardless of CWD
sys.path.insert(0, str(Path(__file__).resolve().parents[2]))

from scrapers.source_utils import SourceStore, soup, table_grid
from scrapers.fertilizer_scraping_and_extraction_suite import (
    SOURCES, extract, quantity, timing, expand_timing, validate_totals)
from scrapers.csr_gnd_portal_crawler import discover, extract_gn_tables

FIXTURES = Path(__file__).parent / 'fixtures'
META = {'requested_url': 'https://doa.gov.lk/test/', 'retrieved_at': '2026-10-15T00:00:00+00:00',
        'sha256': 'a'*64, 'snapshot_file': 'test.html'}


class ExtractionTests(unittest.TestCase):
    def test_real_rrdi_table_spans_scope_and_totals(self):
        source = dict(SOURCES['rrdi_izdz_irrigated'], id='rrdi_izdz_irrigated')
        rows, totals = extract(source, soup((FIXTURES/'rrdi.html').read_text(encoding='utf-8')), META)
        self.assertEqual((len(rows), len(totals)), (15, 3))
        self.assertIn('Except', rows[0]['target_district_scope'])
        self.assertIn('Delthota', rows[0]['target_district_scope'])
        self.assertIsNone(rows[0]['urea_kg_per_ha'])
        self.assertEqual(rows[0]['tsp_kg_per_ha'], 55)
        self.assertEqual(rows[4]['timing_days_after_establishment'], 49)
        self.assertFalse(any(r['application_stage']=='Total' for r in rows))
        self.assertEqual(len(validate_totals(rows, totals)[1]), 12)
        broken = copy.deepcopy(totals)
        broken[0]['urea_kg_per_ha'] -= 1
        with self.assertRaises(ValueError):
            validate_totals(rows, broken)
        unresolved = copy.deepcopy(rows)
        for row in unresolved:
            row['znso4_kg_per_ha'] = None
        _, checks = validate_totals(unresolved, copy.deepcopy(totals))
        self.assertTrue(any(c['status'] == 'UNRESOLVED_MISSING_CELLS' for c in checks))

    def test_real_tomato_preserves_before_planting_and_nulls(self):
        rows, totals = extract(dict(SOURCES['hordi_tomato'], id='hordi_tomato'),
                               soup((FIXTURES/'tomato.html').read_text(encoding='utf-8')), META)
        self.assertEqual(len(rows), 3)
        self.assertEqual((rows[0]['timing_min'],rows[0]['timing_max']),(-2,-1))
        self.assertEqual(rows[0]['timing_reference'], 'planting')
        self.assertIn('except Badulla', rows[0]['target_district_scope'])
        totals, _ = validate_totals(rows, totals)
        self.assertEqual(totals[0]['urea_kg_per_ha'], 195)
        self.assertIsNone(totals[0]['tsp_kg_per_ha'])
        self.assertIsNone(rows[0]['znso4_kg_per_ha'])

    def test_ranges_months_and_repeated_applications(self):
        self.assertEqual(timing('3-4 weeks after planting','planting')['timing_max'],4)
        self.assertEqual(timing('2.5 -3 Month of Planting','planting')['timing_min'],2.5)
        self.assertIsNone(timing('1 month after planting','planting')['timing_days_after_establishment'])
        labels=expand_timing('Top dressing (4, 6 & 8 weeks after planting)')
        self.assertEqual(len(labels),3)
        self.assertEqual([timing(x,'planting')['timing_min'] for x in labels],[4,6,8])

    def test_null_zero_and_invalid_values(self):
        for raw in ['', '–', '—', '-']:
            self.assertIsNone(quantity(raw))
        self.assertEqual(quantity('0'),0)
        for raw in ['-1','NaN','inf','55 kg','1,200']:
            with self.assertRaises(ValueError):quantity(raw)

    def test_layout_change_fails(self):
        with self.assertRaises(ValueError):
            extract(dict(SOURCES['hordi_tomato'],id='hordi_tomato'),soup('<p>Access denied</p>'),META)

    def test_span_grid(self):
        table=soup('<table><tr><td rowspan="2">A</td><td colspan="2">B</td></tr><tr><td></td><td>C</td></tr></table>').table
        self.assertEqual(table_grid(table),[['A','B','B'],['A','','C']])

    def test_offline_checksum_and_no_network(self):
        with tempfile.TemporaryDirectory() as directory:
            path=Path(directory)
            raw=b'<html>snapshot</html>'
            (path/'saved.html').write_bytes(raw)
            meta=dict(META,encoding='utf-8',snapshot_file='saved.html',sha256=hashlib.sha256(raw).hexdigest())
            (path/'test.json').write_text(json.dumps(meta))
            with patch('scrapers.source_utils.urlopen',side_effect=AssertionError('Network in offline mode')):
                SourceStore(path,offline=True).get('test',META['requested_url'])
            (path/'saved.html').write_bytes(b'changed')
            with self.assertRaises(ValueError):
                SourceStore(path,offline=True).get('test',META['requested_url'])
            with self.assertRaises(FileNotFoundError):
                SourceStore(path,offline=True).get('missing',META['requested_url'])

    def test_gn_discovery_uses_source_urls(self):
        page=soup(''.join(f'<select id="{key}"><option>Select</option><option value="list.php?id=X&amp;mark={i}">X</option></select>' for i,key in enumerate(['site1','site2','site3'])))
        options=discover(page)
        self.assertEqual(len(options),3)
        self.assertEqual(options[-1]['url'],'https://csrforgnd.doa.gov.lk/list.php?id=X&mark=2')
        with self.assertRaises(ValueError):discover(soup('<html/>'))

    def test_gn_extract_and_reject_unknown_layout(self):
        option={'kind':'district','label':'Test','url':META['requested_url']}
        page=soup('<table><tr><th>GN Code</th><th>GN Name</th></tr><tr><td>001</td><td>Example</td></tr></table>')
        rows=extract_gn_tables(page,option,META)
        self.assertEqual(rows[0]['cells']['GN Code'],'001')
        with self.assertRaises(ValueError):extract_gn_tables(soup('<p>Captcha</p>'),option,META)
        with self.assertRaises(ValueError):extract_gn_tables(soup(str(page)+'<a href="?page=2">Next</a>'),option,META)


if __name__=='__main__':unittest.main()
