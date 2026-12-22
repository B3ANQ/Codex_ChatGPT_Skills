#!/usr/bin/env python3
"""Local CV text-PDF rendering and extraction checks. Never an ATS certificate."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import unicodedata
from xml.sax.saxutils import escape


def load(path):
    def unique(pairs):
        value={}
        for key,item in pairs:
            if key in value:raise ValueError('Duplicate JSON key: '+key)
            value[key]=item
        return value
    return json.loads(Path(path).read_text(encoding='utf-8'),object_pairs_hook=unique)


def text(value,label,required=False):
    if not isinstance(value,str) or (required and not value.strip()):
        raise ValueError('Expected '+('nonempty ' if required else '')+'text: '+label)
    return value.strip()


def segments(data):
    """Validate the common content contract and return labelled, ordered text."""
    if not isinstance(data,dict):raise ValueError('CV content must be an object.')
    review=data.get('review',{})
    if not isinstance(review,dict) or review.get('unverified_fields'):
        raise ValueError('Resolve review.unverified_fields before exporting/checking a final CV.')
    identity=data.get('identity',{})
    if not isinstance(identity,dict):raise ValueError('identity must be an object.')
    result=[('identity.name',text(identity.get('name'),'name',True)),
            ('identity.headline',text(identity.get('headline'),'headline',True))]
    contacts=identity.get('contacts')
    if not isinstance(contacts,list) or not contacts:raise ValueError('Provide at least one approved contact item.')
    for i,contact in enumerate(contacts):
        if not isinstance(contact,dict):raise ValueError('Each contact must be an object with label and value.')
        text(contact.get('label'),'contact label',True)
        result.append((f'contact.{i}',text(contact.get('value'),'contact value',True)))
    sections=data.get('sections')
    if not isinstance(sections,list) or not sections:raise ValueError('Provide nonempty sections.')
    ids=set()
    for section in sections:
        if not isinstance(section,dict):raise ValueError('Each section must be an object.')
        sid=text(section.get('id'),'section id',True)
        if sid in ids:raise ValueError('Duplicate section id: '+sid)
        ids.add(sid);result.append((sid+'.heading',text(section.get('heading'),'section heading',True)))
        items=section.get('items')
        if not isinstance(items,list) or not items:raise ValueError('Section items must be nonempty.')
        for i,item in enumerate(items):
            if not isinstance(item,dict):raise ValueError('Each entry must be an object.')
            prefix=f'{sid}.{i}';before=len(result)
            for key in ('title','subtitle','dates','location'):
                value=text(item.get(key,''),prefix+'.'+key)
                if value:result.append((prefix+'.'+key,value))
            for key in ('paragraphs','bullets'):
                values=item.get(key,[])
                if not isinstance(values,list):raise ValueError(key+' must be an array of strings.')
                for j,value in enumerate(values):result.append((f'{prefix}.{key}.{j}',text(value,key,True)))
            if len(result)==before:raise ValueError('Empty CV entry: '+prefix)
    return result


def normalized(value):
    value=unicodedata.normalize('NFKC',value).translate(str.maketrans({'’':"'",'‘':"'",'–':'-','—':'-','\u00ad':''}))
    return re.sub(r'\s+',' ',value).strip().casefold()


def compare(actual,expected):
    actual=normalized(actual);cursor=0;missing=[];out_of_order=[]
    for label,value in expected:
        needle=normalized(value)
        if needle not in actual:missing.append(label);continue
        position=actual.find(needle,cursor)
        if position<0:out_of_order.append(label)
        else:cursor=position+len(needle)
    return {'passed':not missing and not out_of_order and bool(actual),
            'missing_segments':missing,'out_of_order_segments':out_of_order,
            'extracted_characters':len(actual)}


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as stream:
        for block in iter(lambda:stream.read(1024*1024),b''):h.update(block)
    return h.hexdigest()


def fresh(path):
    path=Path(path)
    if path.exists():raise ValueError('Existing output preserved; choose a new revision: '+str(path))
    path.parent.mkdir(parents=True,exist_ok=True)


def audit(pdf,content,max_bytes=None):
    from pypdf import PdfReader
    expected=segments(load(content));reader=PdfReader(str(pdf))
    if reader.is_encrypted:raise ValueError('Use an unencrypted application PDF.')
    if not reader.pages:raise ValueError('PDF contains no pages.')
    checks={}
    for mode in ('default','layout'):
        pages=[page.extract_text(**({'extraction_mode':'layout'} if mode=='layout' else {})) or '' for page in reader.pages]
        checks[mode]=compare('\n'.join(pages),expected)
    size=Path(pdf).stat().st_size
    limit_ok=max_bytes is None or size<=max_bytes
    ok=all(c['passed'] for c in checks.values()) and limit_ok
    return {'status':'text_checks_passed_review_pending' if ok else 'text_checks_failed',
        'pdf_sha256':digest(pdf),'content_sha256':digest(content),'page_count':len(reader.pages),
        'page_sizes_pt':[[round(float(p.mediabox.width),2),round(float(p.mediabox.height),2)] for p in reader.pages],
        'bytes':size,'portal_limit_bytes':max_bytes,'within_declared_limit':limit_ok,
        'expected_segments':len(expected),'extraction':checks,
        'annotation_count':sum(len(p.get('/Annots',[])) for p in reader.pages),
        'warnings':['Local pypdf checks only; no employer ATS was tested.',
            'Visual layout, links, truthfulness, role relevance and accessibility require separate review.']}


def choose_fonts(regular,bold):
    if bool(regular)!=bool(bold):raise ValueError('Provide both --font and --bold-font, or neither.')
    if regular:return Path(regular),Path(bold)
    pairs=[('/System/Library/Fonts/Supplemental/Arial.ttf','/System/Library/Fonts/Supplemental/Arial Bold.ttf'),
           ('/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf'),
           ('C:/Windows/Fonts/arial.ttf','C:/Windows/Fonts/arialbd.ttf')]
    for a,b in pairs:
        if Path(a).is_file() and Path(b).is_file():return Path(a),Path(b)
    raise ValueError('Supply licensed local TrueType fonts with --font and --bold-font.')


def render(content,output,regular=None,bold=None,paper='a4'):
    from reportlab.lib import colors
    from reportlab.lib.enums import TA_LEFT
    from reportlab.lib.pagesizes import A4,letter
    from reportlab.lib.styles import ParagraphStyle
    from reportlab.pdfbase import pdfmetrics
    from reportlab.pdfbase.ttfonts import TTFont
    from reportlab.platypus import SimpleDocTemplate,Paragraph
    data=load(content);expected=segments(data);fresh(output)
    regular,bold=choose_fonts(regular,bold)
    for name,path in (('CVRegular',regular),('CVBold',bold)):
        font=TTFont(name,str(path));pdfmetrics.registerFont(font)
        missing={c for _,value in expected for c in value if not c.isspace() and ord(c) not in font.face.charToGlyph}
        if missing:raise ValueError('Font lacks required glyphs: '+', '.join(sorted(missing)))
    styles={key:ParagraphStyle(key,fontName='CVBold' if key in ('name','heading','title') else 'CVRegular',
        fontSize=size,leading=leading,spaceAfter=after,spaceBefore=before,textColor=colors.HexColor(color),
        alignment=TA_LEFT,keepWithNext=key in ('heading','title'))
        for key,size,leading,after,before,color in [
            ('name',25,29,5,0,'#172B4D'),('headline',12,16,6,0,'#172B4D'),
            ('contact',10,13,2,0,'#243348'),('heading',11.5,15,6,13,'#172B4D'),
            ('title',10.5,14,2,5,'#182230'),('body',10.5,14.5,4,0,'#182230')]}
    flow=[]
    for label,value in expected:
        kind=('name' if label=='identity.name' else 'headline' if label=='identity.headline' else
              'contact' if label.startswith('contact.') else 'heading' if label.endswith('.heading') else
              'title' if label.endswith('.title') else 'body')
        prefix='- ' if '.bullets.' in label else ''
        flow.append(Paragraph(escape(prefix+value).replace('\n','<br/>'),styles[kind]))
    document=SimpleDocTemplate(str(output),pagesize=A4 if paper=='a4' else letter,
        leftMargin=42,rightMargin=42,topMargin=38,bottomMargin=38,
        title=data['identity']['name']+' - '+data['identity']['headline'],author=data['identity']['name'])
    # Exclusive creation was checked before rendering; never use this as a Figma-source substitute.
    document.build(flow)
    return {'status':'rendered_review_pending','file':str(Path(output).resolve()),
            'source':'approved canonical content; ReportLab text PDF fallback, not a Figma export',
            'photo_included':False}


def main():
    parser=argparse.ArgumentParser(description=__doc__);commands=parser.add_subparsers(dest='command',required=True)
    a=commands.add_parser('audit');a.add_argument('pdf',type=Path);a.add_argument('--content',type=Path,required=True)
    a.add_argument('--report',type=Path,required=True);a.add_argument('--max-bytes',type=int)
    r=commands.add_parser('render');r.add_argument('content',type=Path);r.add_argument('--output',type=Path,required=True)
    r.add_argument('--font',type=Path);r.add_argument('--bold-font',type=Path);r.add_argument('--paper',choices=('a4','letter'),default='a4')
    args=parser.parse_args()
    try:
        if args.command=='audit':
            if args.max_bytes is not None and args.max_bytes<=0:raise ValueError('--max-bytes must be positive.')
            fresh(args.report);result=audit(args.pdf,args.content,args.max_bytes)
            with args.report.open('x',encoding='utf-8') as stream:json.dump(result,stream,ensure_ascii=False,indent=2);stream.write('\n')
        else:result=render(args.content,args.output,args.font,args.bold_font,args.paper)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 1 if result['status']=='text_checks_failed' else 0
    except (OSError,ValueError,TypeError,KeyError,ImportError) as error:
        print('CV operation blocked: '+str(error),file=sys.stderr);return 2


if __name__=='__main__':sys.exit(main())
