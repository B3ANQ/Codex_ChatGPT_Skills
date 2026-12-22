#!/usr/bin/env python3
"""Prepare direct local libraries and free model files. Downloads are setup-only.
Default is a read-only doctor. Production never calls this download code.
"""
import argparse
import importlib.util
import json
import os
from pathlib import Path
import platform
import subprocess
import sys
import urllib.request
import venv
from local_common import DEFAULT_RUNTIME,HERE,ROOT,sha256,write_json

VOICE_FILES={
 'kokoro-v1.0.onnx':'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/kokoro-v1.0.onnx',
 'voices-v1.0.bin':'https://github.com/thewh1teagle/kokoro-onnx/releases/download/model-files-v1.1/voices-v1.0.bin'}
WAN_REPO='Wan-AI/Wan2.1-T2V-1.3B-Diffusers'


def python_path(runtime):
    return runtime/'venv'/('Scripts/python.exe' if os.name=='nt' else 'bin/python')


def builtin_config(runtime,python=None,footage_only=False):
    runtime=Path(runtime).resolve();py=str(python or python_path(runtime));script=str(HERE/'builtin_stages.py')
    models=runtime/'models'
    dependencies={'voice':[],'alignment':['voice'],'visuals':['voice','alignment'],
        'assembly':['voice','alignment','visuals'],'verification':['assembly']}
    outputs={'voice':['narration.wav','voice-report.json'],'alignment':['aligned-video.json','captions.srt'],
        'visuals':['media-manifest.json'],'assembly':['video.mp4','render-receipt.json'],'verification':['quality-report.json']}
    modules={'voice':['kokoro_onnx','numpy'],'alignment':[],
        'visuals':([] if footage_only else ['torch','diffusers','transformers']),
        'assembly':['PIL','imageio_ffmpeg'],'verification':['imageio_ffmpeg']}
    stages=[]
    for sid,deps in dependencies.items():
        argv=[py,script,sid,'--bundle','{bundle}','--output','{output}','--models',str(models),'--media-root','{project}']
        for dep in deps:argv+=['--'+dep,'{stage_'+dep+'}']
        if sid=='visuals' and footage_only:argv+=['--footage-only']
        files=[str(HERE/'builtin_stages.py'),str(HERE/'local_common.py'),str(HERE/'validate_video.py'),str(ROOT/'assets/video.schema.json')]
        if sid=='voice':files += [str(models/'kokoro'/n) for n in VOICE_FILES]
        if sid=='visuals' and not footage_only:
            wan=models/'wan';files+=[str(wan/'model_index.json')]
            files += [str(p) for p in wan.rglob('*') if p.is_file() and '.cache' not in p.parts]
        stages.append({'stage_id':sid,'depends_on':deps,'argv':argv,'required_files':sorted(set(files)),
            'python_modules':modules[sid],'outputs':outputs[sid]})
    return {'schema_version':'1.0','external_network_allowed':False,'stages':stages}


def doctor(runtime):
    runtime=Path(runtime).resolve();py=python_path(runtime)
    packages=['kokoro_onnx','numpy','PIL','imageio_ffmpeg','torch','diffusers','transformers','pypdf','pypdfium2','llama_cpp']
    available={p:False for p in packages}
    if py.is_file():
        code='import importlib.util,json; print(json.dumps({n:importlib.util.find_spec(n) is not None for n in '+repr(packages)+'}))'
        p=subprocess.run([str(py),'-c',code],capture_output=True,text=True)
        if p.returncode==0:available=json.loads(p.stdout)
    return {'platform':platform.system(),'architecture':platform.machine(),'runtime':str(runtime),
        'python':str(py),'packages':available,'voice_files':{n:(runtime/'models/kokoro'/n).is_file() for n in VOICE_FILES},
        'planner_gguf_present':(runtime/'models/planner/model.gguf').is_file(),
        'wan_index_present':(runtime/'models/wan/model_index.json').is_file(),
        'image_index_present':(runtime/'models/sd15/model_index.json').is_file(),
        'ocr_tesseract_available':__import__('shutil').which('tesseract') is not None,
        'inference_tested':False,'note':'No MCP, application connection or local HTTP server. A model file alone does not prove supported inference or professional quality.'}


def download(url,target):
    target=Path(target)
    if target.is_file():return {'path':str(target),'sha256':sha256(target),'origin':'existing local file; source not authenticated by this installer'}
    target.parent.mkdir(parents=True,exist_ok=True);part=target.with_name(target.name+'.part')
    if part.exists():raise ValueError('Partial download preserved: '+str(part))
    try:
        with urllib.request.urlopen(url,timeout=30) as source,part.open('xb') as out:
            while True:
                chunk=source.read(1024*1024)
                if not chunk:break
                out.write(chunk)
        if part.stat().st_size==0:raise ValueError('Empty model download.')
        part.rename(target)
    except Exception:
        # Preserve the partial for diagnosis; never claim it is a model.
        raise
    return {'path':str(target),'source_url':url,'sha256':sha256(target),
        'integrity':'Observed SHA-256 after HTTPS download, not an independently pinned publisher digest.'}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--runtime',type=Path,default=DEFAULT_RUNTIME)
    p.add_argument('--install',action='store_true',help='Install free Python dependencies into an isolated local venv.')
    p.add_argument('--with-pdf',action='store_true',help='Install PDF extraction and direct GGUF local planning dependencies.')
    p.add_argument('--planner-metal',action='store_true',help='Build llama.cpp with Metal on Apple Silicon; requires GPU access in the execution environment. Default PDF setup uses the portable CPU backend.')
    p.add_argument('--with-video',action='store_true',help='Also install direct Wan inference dependencies.')
    p.add_argument('--with-image',action='store_true',help='Install direct SD1.5 image generation for explicit image_motion.')
    p.add_argument('--wheelhouse',type=Path,help='Install using local wheels only, without contacting PyPI.')
    p.add_argument('--download',choices=('voice','video','image','both','planner','voice,planner','all'),help='Explicit one-time internet download; all includes both visual backends.')
    p.add_argument('--image-revision',help='Optional immutable SD1.5 repository revision.')
    p.add_argument('--planner-revision',help='Optional immutable Qwen GGUF repository revision.')
    p.add_argument('--video-revision',help='Exact Hugging Face model commit; otherwise resolve and record one during setup.')
    p.add_argument('--write-config',type=Path)
    p.add_argument('--footage-only',action='store_true',help='Use ready local footage and omit Wan from the pipeline prerequisites.')
    args=p.parse_args();runtime=args.runtime.resolve()
    try:
        if args.install:
            if not (3,10)<=sys.version_info[:2]<(3,14):raise ValueError('Use Python 3.10–3.13 (3.12 recommended) for the neural runtime.')
            if not python_path(runtime).is_file():venv.EnvBuilder(with_pip=True).create(runtime/'venv')
            command=[str(python_path(runtime)),'-m','pip','install','--retries','0','--timeout','10','-r',str(ROOT/'assets/requirements-local-core.txt')]
            if args.with_pdf:command+=['-r',str(ROOT/'assets/requirements-local-pdf.txt')]
            if args.with_video:command+=['-r',str(ROOT/'assets/requirements-local-video.txt')]
            if args.with_image:command+=['-r',str(ROOT/'assets/requirements-local-image.txt')]
            if args.wheelhouse:command+=['--no-index','--find-links',str(args.wheelhouse.resolve())]
            environment=dict(os.environ)
            if args.with_pdf and platform.system()=='Darwin' and platform.machine()=='arm64':environment.setdefault('CMAKE_ARGS','-DGGML_METAL='+('ON' if args.planner_metal else 'OFF'))
            result=subprocess.run(command,env=environment)
            if result.returncode:raise ValueError('Dependency installation failed. Retry with working download access or a matching local wheelhouse. Existing files are preserved.')
            frozen=subprocess.run([str(python_path(runtime)),'-m','pip','freeze'],capture_output=True,text=True,check=True)
            (runtime/'installed-requirements.txt').write_text(frozen.stdout)
        if args.download:
            runtime.mkdir(parents=True,exist_ok=True);lock=runtime/'model-downloads.json'
            receipts=json.loads(lock.read_text()) if lock.exists() else {}
            if args.download in ('voice','both','voice,planner','all'):
                for name,url in VOICE_FILES.items():
                    receipts[name]=download(url,runtime/'models/kokoro'/name);write_json(lock,receipts)
            if args.download in ('video','both','all'):
                from local_video import wan_memory_check
                wan_memory_check()
                # Run through the isolated environment so huggingface_hub is available.
                code='''import json,sys
from huggingface_hub import HfApi,snapshot_download
repo,dest,revision=sys.argv[1:]
info=HfApi().model_info(repo,revision=revision or None,files_metadata=True)
print('Pinned model revision:',info.sha,flush=True)
size=sum(getattr(s,'size',0) or 0 for s in info.siblings)
print('Repository bytes:',size,flush=True)
import shutil,pathlib
probe=pathlib.Path(dest);probe.mkdir(parents=True,exist_ok=True)
if shutil.disk_usage(probe).free<size+8*1024**3:raise RuntimeError('Insufficient disk: preserve at least 8 GiB beyond model download.')
snapshot_download(repo,revision=info.sha,local_dir=dest,allow_patterns=['model_index.json','scheduler/*','tokenizer/*','text_encoder/*.json','text_encoder/*.safetensors','vae/*.json','vae/*.safetensors','transformer/*.json','transformer/*.safetensors','*.md','LICENSE*'])
open(dest+'/creator-model-revision.json','w').write(json.dumps({'repository':repo,'revision':info.sha}))
'''
                subprocess.run([str(python_path(runtime)),'-c',code,WAN_REPO,str(runtime/'models/wan'),args.video_revision or ''],check=True)
            if args.download in ('image','all'):
                repo='stable-diffusion-v1-5/stable-diffusion-v1-5'
                url='https://huggingface.co/api/models/'+repo+('/revision/'+args.image_revision if args.image_revision else '')+'?blobs=true'
                with urllib.request.urlopen(url,timeout=30) as response:info=json.load(response)
                files=[f for f in info['siblings'] if f['rfilename'].endswith('.json') or f['rfilename'].endswith('.fp16.safetensors') or f['rfilename'].startswith('tokenizer/') or f['rfilename'] in ('README.md','LICENSE')]
                # Only one precision; never download the redundant full checkpoint or .bin pickles.
                size=sum(f.get('size',0) or 0 for f in files if not (runtime/'models/sd15'/f['rfilename']).is_file())
                if __import__('shutil').disk_usage(runtime).free<size+8*1024**3:raise ValueError('Insufficient disk for SD1.5 plus 8 GiB working space.')
                print('SD1.5 pinned revision:',info['sha'],'download bytes:',size,flush=True)
                for f in files:
                    name=f['rfilename'];print('Local setup:',name,flush=True)
                    receipts['sd15/'+name]=download('https://huggingface.co/'+repo+'/resolve/'+info['sha']+'/'+name,runtime/'models/sd15'/name)
                    receipts['sd15/'+name]['repository_revision']=info['sha'];write_json(lock,receipts)
                write_json(runtime/'models/sd15/creator-model-revision.json',{'repository':repo,'revision':info['sha'],'license':'CreativeML OpenRAIL-M; use restrictions apply, see model card.'})
        if args.download in ('planner','voice,planner','all'):
            repo='Qwen/Qwen3-4B-GGUF'
            url='https://huggingface.co/api/models/'+repo+('/revision/'+args.planner_revision if args.planner_revision else '')
            with urllib.request.urlopen(url,timeout=30) as response:info=json.load(response)
            names=[f['rfilename'] for f in info['siblings'] if f['rfilename'].lower().endswith('.gguf') and 'q4_k_m' in f['rfilename'].lower() and '-00001-of-' not in f['rfilename']]
            if len(names)!=1:raise ValueError('Expected exactly one non-sharded Q4_K_M GGUF; inspect repository before setup.')
            if __import__('shutil').disk_usage(runtime).free<6*1024**3:raise ValueError('Insufficient free disk for planner plus working space.')
            receipts['planner']=download('https://huggingface.co/'+repo+'/resolve/'+info['sha']+'/'+names[0],runtime/'models/planner/model.gguf')
            receipts['planner']['repository_revision']=info['sha'];write_json(lock,receipts)
        if args.write_config:
            if args.write_config.exists():raise ValueError('Config already exists; preserve it and choose a new path.')
            args.write_config.parent.mkdir(parents=True,exist_ok=True)
            write_json(args.write_config,builtin_config(runtime,footage_only=args.footage_only))
        print(json.dumps(doctor(runtime),indent=2))
        return 0
    except (OSError,ValueError,subprocess.CalledProcessError) as error:
        print('Local setup incomplete: '+str(error),file=sys.stderr);return 1


if __name__=='__main__':sys.exit(main())
