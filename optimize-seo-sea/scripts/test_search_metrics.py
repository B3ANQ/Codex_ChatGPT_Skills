"""Verify weighted metrics, source separation and honest missing-data behavior."""
import copy
from decimal import Decimal
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest
from analyze_search_metrics import analyze, load_json

ROOT=Path(__file__).resolve().parents[1]
EXAMPLE=load_json(ROOT/'assets/example-search-metrics.json')


class SearchMetricsTests(unittest.TestCase):
    def data(self):return copy.deepcopy(EXAMPLE)

    def test_weighted_ratios_use_totals_not_mean_row_ratios(self):
        result=analyze(self.data());group=result['groups'][0]
        self.assertEqual(group['totals']['impressions'],1500)
        self.assertEqual(group['totals']['cost'],Decimal('200'))
        self.assertEqual(group['derived']['ctr'],Decimal('.1'))
        self.assertEqual(group['derived']['click_conversion_rate'],Decimal('.1'))
        self.assertEqual(group['derived']['value_roas'],Decimal('4.75'))
        self.assertNotEqual(group['derived']['value_roas'],Decimal('6.5'))
        self.assertEqual(group['derived']['cpa'].quantize(Decimal('.01')),Decimal('13.33'))
        self.assertIn('Synthetic',result['input_notes'])

    def test_sources_currencies_periods_and_attribution_are_not_blended(self):
        for field,value in [('source','microsoft_advertising'),('account_id','other'),('channel','seo'),
                            ('currency','USD'),('timezone','UTC'),('period_start','2026-12-02'),
                            ('attribution_basis','Different conversion model/window')]:
            with self.subTest(field=field):
                data=self.data();data['records'][1][field]=value
                self.assertEqual(len(analyze(data)['groups']),2)

    def test_missing_coverage_is_unknown_not_zero_or_partial_total(self):
        data=self.data();data['records'][1]['metrics']['conversions']=None
        data['records'][1]['metrics']['cost']=None
        group=analyze(data)['groups'][0]
        self.assertIsNone(group['totals']['conversions']);self.assertIsNone(group['totals']['cost'])
        for name in ['click_conversion_rate','cpc','cpa','value_roas']:self.assertIsNone(group['derived'][name])
        self.assertEqual(group['derived']['ctr'],Decimal('.1'))
        self.assertEqual(group['coverage']['conversions'],1);self.assertEqual(len(group['warnings']),2)

    def test_zero_denominators_do_not_become_infinity(self):
        data=self.data()
        for row in data['records']:
            row['metrics']={'impressions':0,'clicks':0,'cost':'0','conversions':'0','conversion_value':'0'}
        group=analyze(data)['groups'][0]
        self.assertTrue(all(value is None for value in group['derived'].values()))

    def test_fractional_attributed_conversions_and_zero_cost(self):
        data=self.data();data['records']=data['records'][:1]
        data['records'][0]['metrics'].update(conversions='2.5',cost='0')
        group=analyze(data)['groups'][0]
        self.assertEqual(group['totals']['conversions'],Decimal('2.5'))
        self.assertEqual(group['derived']['cpa'],Decimal('0'));self.assertIsNone(group['derived']['value_roas'])

    def test_unmonetized_search_counts_do_not_require_inventing_currency(self):
        data=self.data();data['records']=data['records'][:1]
        row=data['records'][0];row.update(channel='seo',currency=None)
        row['metrics'].update(cost=None,conversions=None,conversion_value=None)
        group=analyze(data)['groups'][0]
        self.assertIsNone(group['dimensions']['currency'])
        self.assertEqual(group['derived']['ctr'],Decimal('.1'))
        self.assertIsNone(group['derived']['cpa'])
        row['metrics']['cost']='10'
        with self.assertRaisesRegex(ValueError,'currency'):analyze(data)

    def test_invalid_missing_or_unknown_fields_are_rejected(self):
        for field,value in [('cost','NaN'),('cost','Infinity'),('cost',''),('cost',True),('cost','-1'),
                            ('conversions','-1'),('clicks',1.5),('impressions',True)]:
            with self.subTest(field=field,value=value):
                data=self.data();data['records'][0]['metrics'][field]=value
                with self.assertRaises(ValueError):analyze(data)
        data=self.data();data['records'][0]['metrics'].pop('cost')
        with self.assertRaises(ValueError):analyze(data)
        data=self.data();data['records'][0]['metrics']['invented_roi']=10
        with self.assertRaises(ValueError):analyze(data)
        data=self.data();data['records'][0]['period_end']='2026-11-30'
        with self.assertRaises(ValueError):analyze(data)
        data=self.data();data['records'][0]['period_start']='20261201'
        with self.assertRaises(ValueError):analyze(data)

    def test_duplicate_ids_segments_and_json_keys_are_rejected(self):
        data=self.data();data['records'][1]['record_id']=data['records'][0]['record_id']
        with self.assertRaisesRegex(ValueError,'record_id'):analyze(data)
        data=self.data();data['records'][1]['segment']=data['records'][0]['segment']
        with self.assertRaisesRegex(ValueError,'segment'):analyze(data)
        with tempfile.TemporaryDirectory() as tmp:
            path=Path(tmp)/'duplicate.json';path.write_text('{"schema_version":"1.0","schema_version":"1.0"}')
            with self.assertRaisesRegex(ValueError,'Duplicate JSON'):load_json(path)
            path.write_text('{"value":NaN}')
            with self.assertRaises(ValueError):load_json(path)

    def test_cli_is_read_only_and_serializes_decimal_ratios(self):
        source=ROOT/'assets/example-search-metrics.json';before=source.read_bytes()
        proc=subprocess.run([sys.executable,str(ROOT/'scripts/analyze_search_metrics.py'),str(source)],capture_output=True,text=True,check=True)
        result=json.loads(proc.stdout)
        self.assertEqual(result['groups'][0]['derived']['value_roas'],'4.75')
        self.assertEqual(source.read_bytes(),before)
        self.assertIn('No account connection/write',result['limitations'][0])


if __name__=='__main__':unittest.main()
