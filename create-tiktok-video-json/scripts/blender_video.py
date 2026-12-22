#!/usr/bin/env python3
"""Prepare narration and register real Blender clips; MCP authoring stays in the agent session."""
import argparse
import copy
import hashlib
import importlib.metadata
import json
from pathlib import Path
import re
import sys
from local_video import DEFAULT, ROOT, align, cmd, ffmpeg, file_path, info, offline, save, sha, validate, voice
from validate_video import load_json


def require_plan(path):
    path=Path(path).resolve();plan=load_json(path)
    errors,_=validate(plan)
    if errors:raise ValueError('; '.join(errors))
    if plan.get('professional_production',{}).get('generation_route')!='blender_mcp':
        raise ValueError('This adapter requires the explicit Blender MCP route.')
    if plan['production']['stage']!='planned':
        raise ValueError('Preserve completed production; use a new planned revision for Blender changes.')
    plan=copy.deepcopy(plan)
    for asset in plan['assets']:
        if asset['status']=='ready':asset['location']=str(file_path(asset['location'],path.parent))
    for obj,key in [(plan.get('source_document',{}),'path'),(plan['blender_production'],'source_blend')]:
        if obj.get(key):
            value=Path(obj[key]).expanduser();obj[key]=str((value if value.is_absolute() else path.parent/value).resolve())
    return path,plan


def identity(path,plan,extra):
    media={a['location']:sha(a['location']) for a in plan['assets'] if a['status']=='ready'}
    code={n:sha(Path(__file__).with_name(n)) for n in ('blender_video.py','local_video.py','validate_video.py')}
    versions={}
    for package in ('imageio-ffmpeg','kokoro-onnx','numpy','onnxruntime'):
        try:versions[package]=importlib.metadata.version(package)
        except importlib.metadata.PackageNotFoundError:pass
    value={'plan_sha256':sha(path),'ready_media':media,'code':code,'schema':sha(ROOT/'assets/video.schema.json'),
           'packages':versions,'ffmpeg_sha256':sha(ffmpeg()),'extra':extra}
    return hashlib.sha256(json.dumps(value,sort_keys=True).encode()).hexdigest()


def output_state(out,digest):
    out=Path(out).expanduser().absolute()
    if out.is_symlink():raise ValueError('Output symlink preserved; choose a fresh revision.')
    if out.exists():
        receipt=out/'blender-adapter-receipt.json'
        if not receipt.is_file():raise ValueError('Existing output preserved; choose a new revision.')
        saved=load_json(receipt)
        if saved.get('input_digest')!=digest:raise ValueError('Inputs changed; preserve this output and use a new revision.')
        for name,value in saved['files'].items():
            if not (out/name).is_file() or sha(out/name)!=value:raise ValueError('Completed adapter file changed; preserve it and use a new revision.')
        return out,dict(saved,reused=True)
    out.mkdir(parents=True,exist_ok=False)
    return out,None


def finish(out,digest,mode):
    result={'status':mode,'input_digest':digest,'mcp_invocation_independently_verified':False,
            'source_blend_opened_by_adapter':False,'visual_and_rights_review':'pending',
            'files':{str(p.relative_to(out)):sha(p) for p in out.rglob('*') if p.is_file()}}
    save(out/'blender-adapter-receipt.json',result)
    return dict(result,output=str(out))


def prepare(path,out,runtime=DEFAULT,speed=1.0):
    if not .9<=speed<=1.1:raise ValueError('Use natural speech speed 0.9–1.1.')
    source,plan=require_plan(path);runtime=Path(runtime).resolve()
    assets={a['asset_id']:a for a in plan['assets']}
    need_voice=any(s['voiceover']['text'].strip() and not (assets.get(s['voiceover']['audio_asset_id'],{}).get('status')=='ready') for s in plan['scenes'])
    models={str(p):sha(p) for p in (runtime/'models/kokoro').glob('*') if p.is_file()} if need_voice else {}
    digest=identity(source,plan,{'mode':'prepare','runtime':str(runtime),'voice_models':models,'speed':speed})
    out,reused=output_state(out,digest)
    if reused:return reused
    save(out/'input.json',plan)
    audio=out/'voice';audio.mkdir();timing=out/'alignment';timing.mkdir()
    voice(plan,audio,runtime,source.parent,speed)
    align(plan,timing,audio)
    aligned=load_json(timing/'aligned-video.json');scenes={s['scene_id']:s for s in aligned['scenes']}
    jobs=[]
    for shot in aligned['blender_production']['shots']:
        scene=scenes[shot['scene_id']]
        jobs.append(dict(shot,visual_asset_id=scene['visual_asset_id'],camera_and_motion=scene['camera_and_motion'],
                         continuity_notes=scene['continuity_notes'],suggested_export=str(out/'shots'/(shot['scene_id']+'.mp4'))))
    save(out/'blender-shots.json',{'status':'planned_for_mcp_authoring','width':1080,'height':1920,'fps':30,
        'render_engine':aligned['blender_production']['render_engine'],'shots':jobs,
        'note':'These are requests, not rendered assets. Adapt export paths on a separate Blender host and transfer actual clips before registration.'})
    return finish(out,digest,'narration_prepared_blender_render_pending')


def probe_clip(path):
    meta=info(path)
    if tuple(meta['size'])!=(1080,1920) or abs(float(meta['fps'])-30)>.001:
        raise ValueError('Final Blender clips must be 1080x1920 at 30 fps; preview files cannot be registered as final shots.')
    decoded=cmd([ffmpeg(),'-nostdin','-v','error','-xerror','-protocol_whitelist','file,pipe','-i',path,
        '-map','0:v:0','-an','-f','null','-progress','pipe:1','-'])
    frames=re.findall(r'^frame=(\d+)\s*$',decoded.stdout,re.M)
    if not frames or int(frames[-1])<1:raise ValueError('No decoded Blender video frames.')
    return int(frames[-1]),meta


def register(path,clips_path,source_blend,out):
    source,plan=require_plan(path);clips_path=Path(clips_path).resolve();clips=load_json(clips_path)
    shots=plan['blender_production']['shots'];expected={s['scene_id'] for s in shots}
    if not isinstance(clips,dict) or set(clips)!=expected:raise ValueError('Clip map must contain exactly the Blender shot scene IDs.')
    if any(s['voiceover']['text'].strip() and (s['voiceover']['timing_status']!='aligned' or not s['voiceover']['audio_asset_id']) for s in plan['scenes']):
        raise ValueError('Prepare measured narration/timing before registering Blender renders.')
    blend=file_path(str(source_blend),Path.cwd())
    if blend.suffix.lower()!='.blend' or blend.stat().st_size==0:raise ValueError('An actual nonempty source .blend file is required.')
    paths={sid:file_path(value,clips_path.parent) for sid,value in clips.items()}
    digest=identity(source,plan,{'mode':'register','source_blend':str(blend),'blend_sha256':sha(blend),
        'clips':{sid:{'path':str(p),'sha256':sha(p)} for sid,p in paths.items()}})
    # Inspect before creating output so missing/corrupt/short shots never become ready.
    checked={};cache={};scenes={s['scene_id']:s for s in plan['scenes']};assets={a['asset_id']:a for a in plan['assets']}
    for shot in shots:
        sid=shot['scene_id'];clip=paths[sid]
        if clip not in cache:cache[clip]=probe_clip(clip)
        frames,meta=cache[clip]
        if frames!=shot['frame_end']-shot['frame_start']+1:raise ValueError(sid+': decoded frames differ from the inclusive Blender frame range.')
        asset=assets[scenes[sid]['visual_asset_id']]
        asset.update(status='ready',location=str(clip),duration_frames=frames)
        checked[sid]={'file':str(clip),'sha256':sha(clip),'decoded_frames':frames,'size':list(meta['size']),'fps':meta['fps']}
    plan['blender_production']['source_blend']=str(blend)
    errors,_=validate(plan)
    if errors:raise ValueError('; '.join(errors))
    out,reused=output_state(out,digest)
    if reused:return reused
    save(out/'video.json',plan)
    save(out/'blender-shots-report.json',{'clips':checked,'source_blend':str(blend),'source_blend_sha256':sha(blend),
        'scope':'Local file hashes and decoded clip properties only; MCP invocation, Blender scene contents, visual quality and rights are not certified.'})
    return finish(out,digest,'blender_clips_registered_final_assembly_pending')


def main():
    parser=argparse.ArgumentParser(description=__doc__);sub=parser.add_subparsers(dest='command',required=True)
    prep=sub.add_parser('prepare');prep.add_argument('plan',type=Path);prep.add_argument('--output-dir',type=Path,required=True)
    prep.add_argument('--runtime',type=Path,default=DEFAULT);prep.add_argument('--speed',type=float,default=1.0)
    reg=sub.add_parser('register');reg.add_argument('plan',type=Path);reg.add_argument('--clips',type=Path,required=True)
    reg.add_argument('--source-blend',type=Path,required=True);reg.add_argument('--output-dir',type=Path,required=True)
    args=parser.parse_args()
    try:
        offline()  # This helper never connects to MCP; the authoring session does that separately.
        result=prepare(args.plan,args.output_dir,args.runtime,args.speed) if args.command=='prepare' else register(args.plan,args.clips,args.source_blend,args.output_dir)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError,KeyError,ImportError,RuntimeError) as error:
        print('Blender video preparation blocked: '+str(error),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
