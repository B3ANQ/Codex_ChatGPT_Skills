#!/usr/bin/env python3
"""Build a self-contained Safari Userscripts helper; no server or runtime fetches."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys
import tempfile
import urllib.request
import zipfile

ROOT=Path(__file__).resolve().parents[1]
VERSION='2.3.0'
SHA='443030004dbf62ecd5fc42f7b96872b96c9e3765f1cba4704a2a4170bb945256'
API='https://addons.mozilla.org/api/v5/addons/addon/grammalecte-fr/'
MODULES=['graphspell/helpers','graphspell/str_transform','graphspell/char_player','graphspell/lexgraph_fr',
    'graphspell/ibdawg','graphspell/spellchecker','text','graphspell/tokenizer','fr/conj','fr/mfsp',
    'fr/phonet','fr/cregex','fr/gc_options','fr/gc_functions','fr/gc_rules','fr/gc_rules_graph','fr/gc_engine']
DATA=['fr/conj_data.json','fr/mfsp_data.json','fr/phonet_data.json','graphspell/_dictionaries/fr-allvars.json']


def sha(path):return hashlib.sha256(Path(path).read_bytes()).hexdigest()


def download():
    target=Path(tempfile.gettempdir())/'creator-skills-grammalecte-js-2.3.0.xpi'
    if target.exists():
        if sha(target)!=SHA:raise ValueError('Different existing engine cache preserved; inspect it first.')
        return target
    with urllib.request.urlopen(API,timeout=20) as response:info=json.load(response)
    current=info['current_version'];asset=current['file']
    if current['version']!=VERSION or asset['hash']!='sha256:'+SHA:raise ValueError('Upstream release changed; verify compatibility and update the pin explicitly.')
    part=target.with_suffix('.part')
    if part.exists():raise ValueError('Partial download preserved: '+str(part))
    with urllib.request.urlopen(asset['url'],timeout=20) as response,part.open('xb') as out:
        size=0
        while True:
            chunk=response.read(1024*1024)
            if not chunk:break
            size+=len(chunk)
            if size>20*1024*1024:raise ValueError('Unexpected engine archive size.')
            out.write(chunk)
    if sha(part)!=SHA:raise ValueError('Engine SHA-256 mismatch; partial file preserved.')
    part.rename(target);return target


def engine_source(archive):
    if sha(archive)!=SHA:raise ValueError('Expected the pinned official Grammalecte 2.3.0 Firefox package, used only as JS/data source.')
    with zipfile.ZipFile(archive) as source:
        if sum(i.file_size for i in source.infolist())>100*1024*1024:raise ValueError('Unexpected engine archive size.')
        def read(name):return source.read('grammalecte/'+name).decode('utf-8')
        data={Path(name).name:read(name) for name in DATA}
        modules=[read(name+'.js') for name in MODULES]
    # Shadow environment probes: reuse the browser engine in a private content-script scope,
    # never let Node/browser auto-loaders choose filesystem or HTTP paths.
    header='''(function () {
      const process=undefined, require=undefined, exports=undefined, browser=undefined, chrome=undefined;
      const XMLHttpRequest=undefined, fetch=undefined, WebSocket=undefined;
      const self={};
'''
    modules.insert(1,'''helpers.loadFile = function(path) {
      const name=String(path).split('/').pop();
      if (!Object.prototype.hasOwnProperty.call(LOCAL_DATA,name)) throw new Error('Unbundled engine resource: '+name);
      return LOCAL_DATA[name];
    };''')
    setup='''
      self.lexgraph_fr=lexgraph_fr;
      let ready=false;
      function initialize() {
        if (ready) return;
        conj.init(LOCAL_DATA['conj_data.json']);
        phonet.init(LOCAL_DATA['phonet_data.json']);
        mfsp.init(LOCAL_DATA['mfsp_data.json']);
        gc_engine.load('JavaScript','aRGB','local-dictionaries');
        // Exercise prose may use straight apostrophes/quotes or three dots.
        // These glyph choices alone must not underline a grammatically valid word.
        gc_engine.setOptions(new Map([['apos',false],['typo',false]]));
        if (!gc_engine.getSpellChecker() || !gc_engine.getSpellChecker().getTokenizer()) throw new Error('Local dictionary unavailable.');
        ready=true;
      }
      return function(text) {
        if (typeof text!=='string' || !text.trim() || text.length>16000) throw new Error('Phrase vide ou trop longue.');
        initialize();
        const grammar=Array.from(gc_engine.parse(text,'FR',false,false));
        const spelling=Array.from(gc_engine.getSpellChecker().parseParagraph(text));
        const errors=[], seen=new Set();
        for (const [kind,list] of [['grammar',grammar],['spelling',spelling]]) for (const item of list) {
          const start=item.nStart, end=item.nEnd;
          if (!Number.isInteger(start)||!Number.isInteger(end)||start<0||end<=start||end>text.length) continue;
          const key=start+':'+end+':'+kind;if(seen.has(key))continue;seen.add(key);
          errors.push({start,end,text:text.slice(start,end),kind,rule:item.sRuleId||'spelling'});
        }
        errors.sort((a,b)=>a.start-b.start||a.end-b.end);
        return {ok:true,text,errors,engine:'Grammalecte 2.3.0 local'};
      };
    })()
'''
    return header+'const LOCAL_DATA='+json.dumps(data,ensure_ascii=False)+';\n'+'\n'.join(modules)+setup


def build(output,archive,selector='',hotkey='h'):
    if not re.fullmatch('[a-z]',hotkey):raise ValueError('Choose a single a-z hotkey.')
    output=Path(output).resolve();helper=ROOT/'assets/page-helper.js'
    identity={'engine_sha256':SHA,'builder':sha(__file__),'helper':sha(helper),'selector':selector,'hotkey':hotkey}
    digest=hashlib.sha256(json.dumps(identity,sort_keys=True).encode()).hexdigest();receipt=output/'build-receipt.json'
    if output.exists():
        if not receipt.is_file():raise ValueError('Existing output preserved; choose a fresh revision directory.')
        saved=json.loads(receipt.read_text())
        if saved['input_sha256']!=digest:raise ValueError('Changed inputs; preserve the existing script and build a new revision.')
        if not all((output/p).is_file() and sha(output/p)==h for p,h in saved['files'].items()):raise ValueError('Bundle was edited; preserve it and create a new revision.')
        return {'status':'existing_intact_bundle_reused','output':str(output)}
    source=engine_source(archive)
    metadata='''// ==UserScript==
// @name         Correcteur français local — Voltaire
// @namespace    creator-skills.local
// @version      1.3.0
// @description  H souligne les erreurs détectées pendant 0,8 seconde ; aucune marque sans erreur, analyse locale.
// @match        https://compte.groupe-voltaire.fr/*
// @match        https://apprentissage.appli3.projet-voltaire.fr/*
// @run-at       document-idle
// @inject-into  content
// @grant        none
// @license      GPL-3.0-only
// ==/UserScript==
'''
    config=json.dumps({'hotkey':hotkey,'sentenceSelector':selector},ensure_ascii=False)
    script=metadata+'\n(function(){\n"use strict";\nconst LOCAL_CONFIG='+config+';\nconst analyzeLocalSentence='+source+';\n'+helper.read_text()+'\n})();\n'
    output.mkdir(parents=True)
    (output/'voltaire-local.user.js').write_text(script,encoding='utf-8')
    (output/'engine.js').write_text(source,encoding='utf-8')
    notice='Grammalecte 2.3.0, Olivier R. / Algoo, GNU GPL v3. Source: https://github.com/algoo/grammalecte ; package: https://addons.mozilla.org/firefox/addon/grammalecte-fr/ .\nBundling modifications: private scope, embedded dictionary/data strings, network-free helpers.loadFile, local DOM overlay adapter. Original source comments retained.\nUserscripts for Safari is a separate open-source GPL-3.0 application: https://github.com/quoid/userscripts .\n'
    (output/'THIRD_PARTY.txt').write_text(notice)
    (output/'USAGE.txt').write_text('Safari on macOS: install/enable Userscripts, choose a local scripts folder, copy voltaire-local.user.js there, and open the extension popup once after adding/editing it. Allow access only to the intended Voltaire domain. Reload the page.\nPress H alone outside editable fields: analyze the current sentence and underline detected errors for 800 ms from drawing. Marks then disappear automatically; another H starts a fresh flash. No continuous monitoring/reveal. Automatic targeting is anchored to the visible Voltaire no-error button; a verified --selector overrides this adapter, and explicit sentence selection is a fallback. Unsupported/ambiguous layouts produce console diagnostics, not guessed corrections. Both the portal and apprentissage.appli3.projet-voltaire.fr exercise host are matched. Keep only one installed version enabled. No native Safari/live-site verification is implied by this build.\nThe script embeds its rules/dictionary; no server, remote @require, API or runtime download. Keep its file downloaded on disk. Absence of underlines means no issue detected, not a proof of grammatical correctness.\nDiagnostics are in the Safari content-script console; failure must not be mistaken for a successful empty analysis.\n')
    files={p.name:sha(p) for p in output.iterdir() if p.is_file()}
    receipt.write_text(json.dumps({'input_sha256':digest,'identity':identity,'files':files,'live_site_verified':False},indent=2)+'\n')
    return {'status':'safari_userscript_built_not_installed','output':str(output),'engine_sha256':SHA,'script_bytes':(output/'voltaire-local.user.js').stat().st_size,'live_site_verified':False}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--output-dir',type=Path,required=True)
    p.add_argument('--engine-xpi',type=Path);p.add_argument('--download-engine',action='store_true');p.add_argument('--selector',default='');p.add_argument('--hotkey',default='h')
    a=p.parse_args()
    try:
        if bool(a.engine_xpi)==bool(a.download_engine):raise ValueError('Use exactly one of --engine-xpi or --download-engine (setup only).')
        print(json.dumps(build(a.output_dir,download() if a.download_engine else a.engine_xpi,a.selector,a.hotkey),ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,zipfile.BadZipFile,KeyError) as error:print('Safari helper build blocked: '+str(error),file=sys.stderr);return 1


if __name__=='__main__':sys.exit(main())
