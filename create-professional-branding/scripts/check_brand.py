#!/usr/bin/env python3
"""Check declared brand contrast pairs and actual local vector exports.
Does not render artwork or certify originality, licensing or accessibility.
"""
import argparse
import json
import math
from pathlib import Path
import re
import sys
import xml.etree.ElementTree as ET

THRESHOLDS={'body_text':4.5,'large_text':3.0,'ui':3.0}


def load(path):
    def unique(pairs):
        value={}
        for key,item in pairs:
            if key in value:raise ValueError('Duplicate JSON key: '+key)
            value[key]=item
        return value
    def invalid(value):raise ValueError('Invalid JSON number: '+value)
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique,parse_constant=invalid)


def rgb(value):
    if not isinstance(value,str) or not re.fullmatch(r'#[0-9a-fA-F]{3}(?:[0-9a-fA-F]{3})?',value):
        raise ValueError('Use opaque #RGB or #RRGGBB colors: '+repr(value))
    digits=value[1:]
    if len(digits)==3:digits=''.join(c*2 for c in digits)
    return [int(digits[i:i+2],16)/255 for i in (0,2,4)]


def luminance(value):
    c=[v/12.92 if v<=0.04045 else ((v+0.055)/1.055)**2.4 for v in rgb(value)]
    return .2126*c[0]+.7152*c[1]+.0722*c[2]


def contrast(foreground,background):
    a,b=sorted((luminance(foreground),luminance(background)))
    return (b+.05)/(a+.05)


def svg_issues(path,release):
    errors=[];warnings=[]
    try:root=ET.parse(path).getroot()
    except ET.ParseError:return ['Invalid SVG XML.'],[]
    tag=lambda e:e.tag.rsplit('}',1)[-1]
    if tag(root)!='svg':errors.append('Expected an SVG root.')
    try:
        box=[float(v) for v in re.split(r'[\s,]+',root.get('viewBox','').strip())]
        if len(box)!=4 or not all(math.isfinite(v) for v in box) or box[2]<=0 or box[3]<=0:raise ValueError()
    except ValueError:errors.append('A finite viewBox with positive width/height is required.')
    elements=list(root.iter());tags=[tag(e) for e in elements]
    if not any(t in ('path','rect','circle','ellipse','polygon','polyline','line','use','text') for t in tags):errors.append('No vector artwork found.')
    if 'image' in tags:(errors if release else warnings).append('Raster image embedded/linked in a vector logo export.')
    if 'text' in tags:(errors if release else warnings).append('Live text in logo export: preserve editable master and outline the distribution copy.')
    for element in elements:
        if tag(element)=='use':
            href=element.get('href') or element.get('{http://www.w3.org/1999/xlink}href','')
            if not href.startswith('#'):errors.append('External/missing vector reference; export must be self-contained.')
    return errors,warnings


def check(path,release=False):
    path=Path(path);data=load(path)
    if not isinstance(data,dict):raise ValueError('Brand manifest must be an object.')
    errors=[];warnings=[];pairs=[];assets=[]
    def unfinished(message):(errors if release else warnings).append(message)
    name=data.get('brand_name','')
    if not isinstance(name,str):raise ValueError('brand_name must be text.')
    if not name.strip():unfinished('Actual brand name is missing.')
    colors=data.get('colors',{})
    if not isinstance(colors,dict) or not colors:raise ValueError('Provide a nonempty colors object.')
    for value in colors.values():rgb(value)
    declared=data.get('contrast_pairs',[])
    if not isinstance(declared,list):raise ValueError('contrast_pairs must be an array.')
    if not declared:unfinished('No application contrast pairs declared.')
    for pair in declared:
        if not isinstance(pair,dict):raise ValueError('Contrast pair must be an object.')
        fg=pair.get('foreground');bg=pair.get('background');usage=pair.get('usage')
        if fg not in colors or bg not in colors:raise ValueError('Contrast pair references an unknown color token.')
        if usage not in THRESHOLDS:raise ValueError('Use body_text, large_text or ui; logo-only pairs have no mandatory text ratio.')
        ratio=contrast(colors[fg],colors[bg]);passed=ratio>=THRESHOLDS[usage]
        pairs.append({'foreground':fg,'background':bg,'usage':usage,'ratio':round(ratio,4),'required':THRESHOLDS[usage],'passed':passed})
        if not passed:errors.append(f'Insufficient {usage} contrast: {fg} on {bg}.')
    fonts=data.get('fonts',[])
    if not isinstance(fonts,list):raise ValueError('fonts must be an array.')
    if not fonts:unfinished('Document the actual typography/font sources and licenses.')
    for font in fonts:
        if not isinstance(font,dict):raise ValueError('Each font must be an object.')
        if not all(isinstance(font.get(k),str) and font[k].strip() for k in ('family','source','license')):
            unfinished('Incomplete font family/source/license documentation.')
    review=data.get('review',{})
    if not isinstance(review,dict) or not isinstance(review.get('pending',[]),list):raise ValueError('review.pending must be an array.')
    if review.get('pending'):unfinished('Unresolved review items remain; never clear them without evidence.')
    exports=data.get('exports',[])
    if not isinstance(exports,list):raise ValueError('exports must be an array.')
    ids=set();svg_count=0
    for asset in exports:
        if not isinstance(asset,dict):raise ValueError('Each export must be an object.')
        aid=asset.get('id');kind=asset.get('kind');location=asset.get('path')
        if not isinstance(aid,str) or not aid or aid in ids:raise ValueError('Export IDs must be nonempty and unique.')
        ids.add(aid)
        if kind not in ('svg','file') or not isinstance(location,str) or not location or '://' in location:
            raise ValueError('Each export needs kind svg/file and a local file path.')
        actual=Path(location).expanduser();actual=actual if actual.is_absolute() else path.resolve().parent/actual
        if not actual.is_file() or actual.stat().st_size==0:
            errors.append('Missing/empty export: '+aid);continue
        if kind=='svg':
            svg_count+=1;e,w=svg_issues(actual,release)
            errors += [aid+': '+v for v in e];warnings += [aid+': '+v for v in w]
        assets.append({'id':aid,'kind':kind,'bytes':actual.stat().st_size})
    if not svg_count:unfinished('No actual SVG logo export available.')
    status='technical_checks_failed' if errors else ('technical_release_checks_passed_review_required' if release else 'draft_checked')
    return {'status':status,'release_mode':release,'contrast_pairs':pairs,'exports':assets,'errors':errors,'warnings':warnings,
        'not_verified':['Rendered appearance and actual small-size legibility','Brand distinction and trademark availability','Font/image rights','Whole-product accessibility and real print reproduction']}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('manifest',type=Path);parser.add_argument('--release',action='store_true');args=parser.parse_args()
    try:
        result=check(args.manifest,args.release);print(json.dumps(result,ensure_ascii=False,indent=2));return 1 if result['errors'] else 0
    except (OSError,ValueError,TypeError) as error:print('Brand check blocked: '+str(error),file=sys.stderr);return 2


if __name__=='__main__':sys.exit(main())
