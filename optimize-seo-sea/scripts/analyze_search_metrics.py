#!/usr/bin/env python3
"""Offline weighted search metrics. Normalized disjoint inputs only; no account writes."""
import argparse
import datetime
from decimal import Decimal, InvalidOperation, localcontext
import json
from pathlib import Path
import re

DIMENSIONS=('source','account_id','channel','currency','timezone','period_start','period_end','attribution_basis')
COUNTS=('impressions','clicks')
METRICS=COUNTS+('cost','conversions','conversion_value')
FIELDS=set(DIMENSIONS)|{'record_id','segment','metrics'}


def load_json(path):
    def pairs(items):
        value={}
        for key,item in items:
            if key in value:raise ValueError('Duplicate JSON object key: '+key)
            value[key]=item
        return value
    def reject(value):raise ValueError('Non-finite JSON number is not accepted.')
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=pairs,parse_float=Decimal,parse_constant=reject)


def amount(value,key):
    if value is None:return None
    if key in COUNTS:
        if type(value) is not int or value<0:raise ValueError(key+' must be a nonnegative JSON integer or null.')
        return value
    if isinstance(value,bool) or not isinstance(value,(int,float,str,Decimal)):
        raise ValueError(key+' must be a finite nonnegative decimal or null.')
    try:number=Decimal(str(value))
    except InvalidOperation as error:raise ValueError('Invalid decimal for '+key) from error
    if not number.is_finite() or number<0:raise ValueError(key+' must be finite and nonnegative.')
    return number


def ratio(numerator,denominator):
    if numerator is None or denominator is None or denominator==0:return None
    return Decimal(numerator)/Decimal(denominator)


def analyze(data):
    if type(data) is not dict or set(data)-{'schema_version','records','notes'} or data.get('schema_version')!='1.0':
        raise ValueError('Expected normalized schema_version 1.0 and records.')
    rows=data.get('records')
    if not isinstance(rows,list) or not rows:raise ValueError('records must be a nonempty list.')
    if 'notes' in data and not isinstance(data['notes'],str):raise ValueError('notes must be text.')
    groups={};ids=set();segments=set()
    for row in rows:
        if type(row) is not dict or set(row)!=FIELDS:raise ValueError('Each record needs exactly the documented fields.')
        for key in FIELDS-{'metrics','currency'}:
            if not isinstance(row[key],str) or not row[key].strip():raise ValueError('Missing nonempty record field: '+key)
        if row['record_id'] in ids:raise ValueError('Duplicate record_id.')
        ids.add(row['record_id'])
        if row['channel'] not in ('seo','sea'):raise ValueError('channel must be seo or sea.')
        if row['currency'] is not None and (not isinstance(row['currency'],str) or not re.fullmatch('[A-Z]{3}',row['currency'])):
            raise ValueError('currency must be a three-letter uppercase identifier, or null without monetary data.')
        if not all(re.fullmatch(r'\d{4}-\d{2}-\d{2}',row[k]) for k in ('period_start','period_end')):raise ValueError('Periods must use YYYY-MM-DD dates.')
        try:start=datetime.date.fromisoformat(row['period_start']);end=datetime.date.fromisoformat(row['period_end'])
        except ValueError as error:raise ValueError('Periods must use ISO calendar dates.') from error
        if start>end:raise ValueError('period_start is after period_end.')
        if not isinstance(row['metrics'],dict) or set(row['metrics'])!=set(METRICS):
            raise ValueError('Metrics need exactly impressions, clicks, cost, conversions and conversion_value.')
        if row['currency'] is None and any(row['metrics'][name] is not None for name in ('cost','conversion_value')):
            raise ValueError('Monetary data requires an actual currency identifier.')
        key=tuple(row[name] for name in DIMENSIONS)
        segment=key+(row['segment'],)
        if segment in segments:raise ValueError('Duplicate segment within the same measurement group.')
        segments.add(segment)
        groups.setdefault(key,[]).append({name:amount(row['metrics'][name],name) for name in METRICS})
    output=[]
    with localcontext() as context:
        context.prec=40
        for key,items in sorted(groups.items(),key=lambda item:tuple('' if value is None else value for value in item[0])):
            coverage={name:sum(row[name] is not None for row in items) for name in METRICS}
            # Missing coverage is never replaced with zero or a partial group total.
            totals={name:sum((row[name] for row in items),0) if coverage[name]==len(items) else None for name in METRICS}
            derived={'ctr':ratio(totals['clicks'],totals['impressions']),
                     'click_conversion_rate':ratio(totals['conversions'],totals['clicks']),
                     'cpc':ratio(totals['cost'],totals['clicks']),
                     'cpa':ratio(totals['cost'],totals['conversions']),
                     'value_roas':ratio(totals['conversion_value'],totals['cost'])}
            warnings=['Incomplete '+name+' coverage; total and dependent ratios are unknown.' for name in METRICS if coverage[name]!=len(items)]
            if derived['ctr'] is not None and derived['ctr']>1:warnings.append('CTR exceeds one; verify compatible click/impression scope.')
            output.append({'dimensions':dict(zip(DIMENSIONS,key)),'records':len(items),'coverage':coverage,
                           'totals':totals,'derived':derived,'warnings':warnings})
    return {'schema_version':'1.0','input_notes':data.get('notes'),'decimal_precision':40,'groups':output,'scope':'Weighted arithmetic on caller-normalized disjoint segments only.',
            'limitations':['No account connection/write, live tracking validation or crawl/index check.',
                           'Attribution comparability, disjoint rows and conversion/value meanings require source verification.',
                           'No profit, incrementality, statistical significance, bid change or performance guarantee is inferred.']}


def json_default(value):
    if isinstance(value,Decimal):return format(value,'f')
    raise TypeError('Unsupported output value')


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('input',type=Path);args=parser.parse_args()
    try:
        print(json.dumps(analyze(load_json(args.input)),ensure_ascii=False,indent=2,default=json_default,allow_nan=False));return 0
    except (OSError,ValueError,TypeError,ArithmeticError) as error:
        print(json.dumps({'status':'blocked','reason':str(error)},ensure_ascii=False));return 1


if __name__=='__main__':raise SystemExit(main())
