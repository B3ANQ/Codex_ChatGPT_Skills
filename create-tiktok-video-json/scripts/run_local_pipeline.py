#!/usr/bin/env python3
"""Run configured local video stages with offline hints and resumable checkpoints.
No models are bundled, downloaded or selected automatically. This orchestrator
is not an OS network sandbox: stage programs must themselves be trusted/offline.
"""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import subprocess
import sys
import time
from urllib.parse import urlparse
from validate_video import load_json, validate

HERE = Path(__file__).resolve().parent
STAGES = ('voice', 'alignment', 'visuals', 'assembly', 'verification')


def digest(path):
    h = hashlib.sha256()
    with Path(path).open('rb') as f:
        for chunk in iter(lambda: f.read(1024*1024), b''):
            h.update(chunk)
    return h.hexdigest()


def save_json(path, value):
    temporary = path.with_suffix(path.suffix + '.new')
    temporary.write_text(json.dumps(value, ensure_ascii=False, indent=2)+'\n')
    os.replace(temporary, path)


def check_config(config, base):
    if not isinstance(config,dict):
        raise ValueError('Local config must be a JSON object.')
    if config.get('schema_version') != '1.0' or config.get('external_network_allowed') is not False:
        raise ValueError('Local config requires schema_version 1.0 and external_network_allowed false.')
    stages = config.get('stages', [])
    if not isinstance(stages,list) or not all(isinstance(s,dict) for s in stages):
        raise ValueError('Local stages must be an array of objects.')
    if [s.get('stage_id') for s in stages] != list(STAGES):
        raise ValueError('Configure voice, alignment, visuals, assembly and verification in that order.')
    found = set(); problems = []; required_files = {}
    for stage in stages:
        sid = stage['stage_id']
        if not isinstance(stage.get('depends_on'), list) or not all(isinstance(n,str) for n in stage['depends_on']) or not set(stage['depends_on']) <= found:
            raise ValueError(sid+': dependencies must name previous stages.')
        # Prevent a plausible but disconnected workflow from skipping timing or final review.
        needed = {'visuals': {'voice','alignment'}, 'alignment': {'voice'},
                  'assembly': {'voice','visuals','alignment'}, 'verification': {'assembly'}}.get(sid,set())
        if not needed <= set(stage['depends_on']):
            raise ValueError(sid+': missing required stage dependencies.')
        found.add(sid)
        argv = stage.get('argv')
        if argv is None:
            problems.append(sid+': no local engine command configured.')
        elif not isinstance(argv,list) or not argv or not all(isinstance(a,str) and a.strip() for a in argv):
            raise ValueError(sid+': argv must be a nonempty string list or null.')
        else:
            for arg in argv:
                for url in re.findall(r'https?://[^\s]+', arg,flags=re.I):
                    raise ValueError('Network endpoints, including local HTTP servers, are forbidden in direct local production.')
                for token in re.findall(r'\{([^{}]+)\}',arg):
                    if token not in {'bundle','output','project'} | {'stage_'+n for n in stage['depends_on']}:
                        # Python/JSON expressions can contain braces; only reserved-looking placeholders matter.
                        if re.fullmatch(r'[a-z_]+',token):
                            raise ValueError('Unknown command placeholder: '+token)
            executable = argv[0]
            if not (shutil.which(executable) or (Path(executable).is_absolute() and Path(executable).is_file() and os.access(executable,os.X_OK))):
                problems.append(sid+': executable unavailable: '+executable)
        modules=stage.get('python_modules',[])
        if not isinstance(modules,list) or not all(isinstance(m,str) and re.fullmatch(r'[A-Za-z_][A-Za-z_0-9.]*',m) for m in modules):
            raise ValueError(sid+': invalid local Python module inventory.')
        if modules and argv and (shutil.which(argv[0]) or Path(argv[0]).is_file()):
            probe='import importlib.util,json; print(json.dumps([n for n in '+repr(modules)+' if importlib.util.find_spec(n) is None]))'
            checked=subprocess.run([argv[0],'-c',probe],capture_output=True,text=True,timeout=30)
            if checked.returncode:
                problems.append(sid+': cannot inspect local Python dependencies.')
            else:
                missing_modules=json.loads(checked.stdout)
                if missing_modules:problems.append(sid+': missing local Python modules: '+', '.join(missing_modules))
        outputs = stage.get('outputs')
        if not isinstance(outputs,list) or not outputs or not all(isinstance(n,str) and n.strip() and not Path(n).is_absolute() and '..' not in Path(n).parts for n in outputs):
            raise ValueError(sid+': outputs must be safe relative file paths.')
        if len(set(outputs)) != len(outputs):
            raise ValueError(sid+': duplicate output paths.')
        if not isinstance(stage.get('required_files'),list) or not all(isinstance(n,str) and n.strip() for n in stage['required_files']):
            raise ValueError(sid+': required_files must be a list of local paths.')
        for name in stage.get('required_files',[]):
            path = Path(name).expanduser()
            path = path if path.is_absolute() else base/path
            if not path.is_file():
                problems.append(sid+': required local file unavailable: '+str(path))
            else:
                required_files[str(path.resolve())] = path
    return stages,problems,required_files


def prepare_bundle(plan, directory):
    save_json(directory/'video.json',plan)
    narration = '\n\n'.join(s['voiceover']['text'] for s in plan['scenes'] if s['voiceover']['text'].strip())
    (directory/'narration.txt').write_text(narration+'\n')
    jobs = [{'scene_id':s['scene_id'],'start_frame':s['start_frame'],'duration_frames':s['duration_frames'],
             'visual_asset':next(a for a in plan['assets'] if a['asset_id']==s['visual_asset_id']),
             'camera_and_motion':s['camera_and_motion'],'continuity_notes':s['continuity_notes']} for s in plan['scenes']]
    save_json(directory/'visual-jobs.json',{'jobs':jobs,'status':'requests_only_not_generated_media'})
    save_json(directory/'quality-review.json',{'status':'pending','checks':plan['production']['checks'],
              'note':'Checkpoint completion proves files exist, not photorealism, natural speech or commercial performance.'})


def _run_pipeline(plan, config, config_base, output, execute=False):
    if not isinstance(plan,dict) or 'professional_production' not in plan:
        raise ValueError('A professional_production profile is required.')
    errors,warnings = validate(plan,load_json(HERE.parent/'assets/video.schema.json'))
    if errors:
        raise ValueError('Invalid plan: '+'; '.join(errors))
    stages,problems,required_files = check_config(config,config_base)
    readiness = {'local_only':True,'ready_to_run':not problems,'missing':problems,
                 'plan_warnings':warnings,'network_isolation':'Offline environment hints; not an OS firewall.',
                 'note':'Configured engines and local weights are required. No cloud API or automatic download is implemented.'}
    if not execute:
        return readiness
    if problems:
        raise ValueError('Local production prerequisites missing: '+'; '.join(problems))
    fingerprint = hashlib.sha256(json.dumps({'plan':plan,'config':config,'project':str(config_base.resolve()),'orchestrator':digest(__file__),
        'required_files':{name:digest(path) for name,path in required_files.items()}},sort_keys=True).encode()).hexdigest()
    output = output.resolve()
    state_path = output/'pipeline-state.json'
    if output.exists():
        if not state_path.is_file():
            raise ValueError('Output exists without this pipeline checkpoint; choose a fresh revision.')
        state = load_json(state_path)
        if state.get('input_digest') != fingerprint:
            raise ValueError('Changed input, code or local model files: preserve prior output and use a new revision.')
        bundle = output/'bundle'
        if state.get('bundle_hashes') != {p.name:digest(p) for p in bundle.iterdir() if p.is_file()}:
            raise ValueError('Prepared input files changed; use a new revision.')
    else:
        output.mkdir(parents=True)
        bundle = output/'bundle';bundle.mkdir()
        prepare_bundle(plan,bundle)
        state = {'input_digest':fingerprint,'status':'prepared','bundle_hashes':{p.name:digest(p) for p in bundle.iterdir() if p.is_file()},'stages':{}}
        save_json(state_path,state)
    environment = dict(os.environ)
    environment.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1',
        HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',NO_PROXY='127.0.0.1,::1',no_proxy='127.0.0.1,::1')
    completed = {}
    for stage in stages:
        sid = stage['stage_id'];history = state['stages'].setdefault(sid,[])
        previous = history[-1] if history else None
        if previous and previous['status']=='completed':
            stage_output = output/previous['directory']
            if set(previous.get('output_hashes',{})) != set(stage['outputs']):
                raise ValueError('Completed stage checkpoint is incomplete: '+sid)
            if not all((stage_output/name).is_file() and digest(stage_output/name)==sha for name,sha in previous['output_hashes'].items()):
                raise ValueError('Completed stage outputs changed: '+sid+'. Use a new revision.')
            completed[sid] = stage_output;continue
        stage_output = output/'stages'/sid/('attempt_'+str(len(history)+1).zfill(3))
        stage_output.mkdir(parents=True)
        replacements = {'bundle':str(bundle),'output':str(stage_output),'project':str(config_base.resolve())}
        replacements.update({'stage_'+key:str(value) for key,value in completed.items()})
        argv = list(stage['argv'])
        for key,value in replacements.items():
            argv = [arg.replace('{'+key+'}',value) for arg in argv]
        attempt = {'status':'running','directory':str(stage_output.relative_to(output)),'started_at_unix':time.time()}
        history.append(attempt);state['status']='running';save_json(state_path,state)
        print('Local stage: '+sid,flush=True)
        with (stage_output/'execution.log').open('wb') as log:
            result = subprocess.run(argv,cwd=config_base,env=environment,stdout=log,stderr=subprocess.STDOUT)
        missing = [n for n in stage['outputs'] if not (stage_output/n).is_file() or (stage_output/n).stat().st_size==0 or not (stage_output/n).resolve().is_relative_to(stage_output)]
        attempt.update(exit_code=result.returncode,finished_at_unix=time.time())
        if result.returncode or missing:
            attempt.update(status='failed',missing_outputs=missing);state['status']='blocked';save_json(state_path,state)
            raise ValueError(sid+' failed; diagnostics preserved. No final video quality is claimed.')
        attempt.update(status='completed',output_hashes={n:digest(stage_output/n) for n in stage['outputs']})
        completed[sid] = stage_output;save_json(state_path,state)
    state['status']='stages_completed_review_pending';save_json(state_path,state)
    return {'status':state['status'],'output':str(output),'stages':{k:str(v) for k,v in completed.items()},
            'note':'Review the actual final export and verification report before declaring the video professionally verified.'}



def run_pipeline(plan, config, config_base, output, execute=False):
    if not execute:
        return _run_pipeline(plan,config,config_base,output,False)
    output=output.resolve();output.parent.mkdir(parents=True,exist_ok=True)
    lock=output.parent/(output.name+'.run-lock')
    try:
        descriptor=os.open(lock,os.O_WRONLY|os.O_CREAT|os.O_EXCL,0o600)
    except FileExistsError:
        raise ValueError('Another run or an interrupted-run lock exists. Inspect it before restarting this revision.')
    try:
        with os.fdopen(descriptor,'w') as stream:
            stream.write(str(os.getpid()))
        return _run_pipeline(plan,config,config_base,output,True)
    finally:
        lock.unlink()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',type=Path);parser.add_argument('--config',type=Path)
    parser.add_argument('--runtime',type=Path,help='Built-in direct runtime directory; default is <skill>/.runtime.')
    parser.add_argument('--footage-only',action='store_true',help='Use ready local footage and omit Wan prerequisites.')
    parser.add_argument('--allow-cpu-video',action='store_true')
    parser.add_argument('--device',choices=('auto','cuda','mps','cpu'),default='auto')
    parser.add_argument('--output-dir',type=Path,default=Path('TikTok_Videos/local-production'))
    parser.add_argument('--run',action='store_true',help='Execute configured trusted local engines; otherwise inspect readiness only.')
    args=parser.parse_args()
    try:
        if args.config:
            config=load_json(args.config);base=args.config.resolve().parent
        else:
            from setup_local_models import builtin_config
            from local_common import DEFAULT_RUNTIME
            config=builtin_config(args.runtime or DEFAULT_RUNTIME,footage_only=args.footage_only)
            base=args.plan.resolve().parent
            visual=next(s for s in config['stages'] if s['stage_id']=='visuals')
            visual['argv']+=['--device',args.device]
            if args.allow_cpu_video:visual['argv'].append('--allow-cpu-video')
        report=run_pipeline(load_json(args.plan),config,base,args.output_dir,args.run)
        print(json.dumps(report,ensure_ascii=False,indent=2));return 0 if report.get('ready_to_run',True) else 1
    except (OSError,ValueError,KeyError,TypeError,subprocess.TimeoutExpired) as error:
        print('Local production blocked: '+str(error),file=sys.stderr);return 1


if __name__=='__main__':
    sys.exit(main())
