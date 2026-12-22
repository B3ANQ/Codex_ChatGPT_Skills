#!/usr/bin/env python3
"""Render a validated TikTok JSON locally on macOS, with no network/API calls."""
import argparse
import copy
import hashlib
import json
import os
from pathlib import Path
import platform
import re
import shutil
import subprocess
import sys
import tempfile
import wave
from validate_video import load_json, validate

HERE=Path(__file__).resolve().parent


def digest(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()


def libraries(explicit=None):
    candidates=[explicit,os.environ.get('CREATOR_LIBAV_DIR'),str(HERE.parent/'.runtime/lib'),'/opt/homebrew/lib','/Applications/OBS.app/Contents/Frameworks']
    for value in candidates:
        if value and all((Path(value)/('lib'+n+'.dylib')).is_file() for n in ('avcodec','avutil','swscale')):
            return str(Path(value).resolve())
    return None


def compile_engine():
    source=HERE/'local_renderer.swift';key=digest(source)[:20]
    cache=Path(tempfile.gettempdir())/'creator-tiktok-runtime'/key
    cache.mkdir(parents=True,exist_ok=True)
    binary=cache/'renderer'
    if not binary.exists():
        compiler=shutil.which('swiftc')
        if not compiler: raise RuntimeError('Swift command-line tools are required for native macOS rendering.')
        temporary=cache/('renderer-'+str(os.getpid()))
        result=subprocess.run([compiler,'-suppress-warnings','-module-cache-path',str(cache/'modules'),str(source),'-o',str(temporary)],capture_output=True,text=True)
        if result.returncode: raise RuntimeError('Cannot compile native renderer: '+result.stderr[-3000:])
        os.replace(temporary,binary)
    return binary


def local_file(location, base):
    if not location or '://' in location: raise RuntimeError('Renderer requires a local file path; remote media is not downloaded.')
    path=Path(location).expanduser()
    path=path if path.is_absolute() else base/path
    if not path.is_file(): raise RuntimeError('Local media not found: '+str(path))
    return str(path.resolve())


def wav_info(path):
    with wave.open(path,'rb') as w:
        if w.getsampwidth()!=2 or w.getnchannels() not in (1,2): raise RuntimeError('Local audio must be 16-bit mono/stereo PCM WAV.')
        return w.getnframes()/w.getframerate()


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('plan',nargs='?',type=Path)
    parser.add_argument('--output-dir',type=Path)
    parser.add_argument('--doctor',action='store_true')
    parser.add_argument('--codec-library-dir')
    parser.add_argument('--no-voice',action='store_true',help='Explicit caption-led render; no silent automatic fallback.')
    parser.add_argument('--voice-name')
    parser.add_argument('--music',choices=('synthesized','existing','none'))
    parser.add_argument('--backend',choices=('auto','software','native'),default='auto')
    args=parser.parse_args()
    lib=libraries(args.codec_library_dir)
    if args.doctor:
        print(json.dumps({'platform':platform.system(),'macos_supported':platform.system()=='Darwin','swiftc':shutil.which('swiftc'),'software_codec_directory':lib,'software_abi_required':'libavutil 60 / libavcodec 62 (FFmpeg 8)','network_required':False,'speech_service':'Installed macOS voices; actual service access must be tested. No automatic voice downloads.','photorealistic_prompt_model':False},indent=2))
        return
    if not args.plan: parser.error('Pass a video JSON or use --doctor.')
    if platform.system()!='Darwin': raise RuntimeError('Built-in renderer currently requires macOS. JSON planning/validation remain portable.')
    plan=load_json(args.plan)
    errors,warnings=validate(plan,load_json(HERE.parent/'assets/video.schema.json'))
    if errors: raise RuntimeError('Invalid plan:\n'+'\n'.join(errors))
    if 'professional_production' in plan:
        raise RuntimeError('This renderer is the vector/still prototype engine. Use run_local_pipeline.py with configured realistic footage and natural local narration; no quality downgrade is allowed.')
    settings=plan.get('local_render',{})
    voice=not args.no_voice and settings.get('voice_enabled',True)
    mode=args.music or settings.get('music_mode','synthesized')
    voice_name=args.voice_name or settings.get('voice_name')
    backend='software' if args.backend=='auto' and lib else ('native' if args.backend=='auto' else args.backend)
    if backend=='software' and not lib: raise RuntimeError('No supported local codec library directory found; use --codec-library-dir or the native backend.')
    prepared=copy.deepcopy(plan);assets={a['asset_id']:a for a in plan['assets']}
    entries=[]
    for scene in prepared['scenes']:
        if not re.fullmatch(r'scene_[0-9]{2,}',scene['scene_id']): raise RuntimeError('Unsafe scene identifier.')
        if 'local_visual' in scene:
            if len(scene['local_visual']['layers'])>300: raise RuntimeError('At most 300 vector layers per scene.')
            for layer in scene['local_visual']['layers']:
                if layer['type']=='text' and not layer.get('text','').strip(): raise RuntimeError('Text layers require text.')
        else:
            visual=assets[scene['visual_asset_id']]
            if visual['kind']!='image' or visual['status']!='ready':
                raise RuntimeError(scene['scene_id']+': supply local_visual layers or a ready local image. Free-text prompts do not generate photorealistic clips locally.')
            scene['_local_image']=local_file(visual['location'],args.plan.resolve().parent)
        if voice and scene['voiceover']['text'].strip():
            aid=scene['voiceover']['audio_asset_id']
            if aid:
                path=local_file(assets[aid]['location'],args.plan.resolve().parent)
                duration=wav_info(path)
                if duration>scene['duration_frames']/30: raise RuntimeError('Provided narration exceeds its scene.')
                scene['_local_voice']=path
                entries.append({'path':path,'start_seconds':scene['start_frame']/30,'duration_seconds':duration,'gain':1})
            else:
                normalized=lambda value: re.sub(r'\W+',' ',value.casefold()).strip()
                if normalized(' '.join(c['text'] for c in scene['captions']))!=normalized(scene['voiceover']['text']):
                    raise RuntimeError('Local speech is synthesized by caption cue: captions must transcribe narration exactly.')
    music_path=None
    if mode=='existing':
        aid=plan['creative']['music_asset_id']
        if not aid: raise RuntimeError('Existing music mode requires a music asset.')
        music_path=local_file(assets[aid]['location'],args.plan.resolve().parent)
        duration=wav_info(music_path)
        if duration<plan['format']['duration_frames']/30 and not plan['creative']['music_loop']:
            raise RuntimeError('Existing music is shorter than the timeline and looping is disabled.')
    media_paths=[scene[k] for scene in prepared['scenes'] for k in ('_local_image','_local_voice') if k in scene]
    if music_path: media_paths.append(music_path)
    media_hashes={path:digest(path) for path in media_paths}
    options={'backend':backend,'voice_enabled':voice,'voice_name':voice_name,'music_mode':mode,'lib':lib}
    sources={p.name:digest(p) for p in (HERE/'render_video.py',HERE/'local_renderer.swift',HERE/'software_h264.py',HERE/'verify_local_media.py')}
    key=hashlib.sha256(json.dumps({'plan':plan,'options':options,'sources':sources,'media_hashes':media_hashes},sort_keys=True).encode()).hexdigest()
    directory=(args.output_dir or Path('TikTok_Videos')/plan['video_id']/('v'+str(plan['revision']).zfill(3))/'render').resolve()
    if directory.exists():
        receipt_path=directory/'render-receipt.json'
        if receipt_path.is_file():
            saved=load_json(receipt_path)
            if saved.get('input_digest')==key and (directory/'video.mp4').is_file() and saved.get('sha256')==digest(directory/'video.mp4'):
                print(json.dumps({'reused':True,'video':str(directory/'video.mp4'),'receipt':str(receipt_path)},indent=2));return
        raise RuntimeError('Output directory already exists with different/incomplete work. Use a new directory; existing files are preserved.')
    binary=compile_engine()
    directory.mkdir(parents=True)
    (directory/'input.json').write_text(json.dumps(plan,ensure_ascii=False,indent=2)+'\n')
    job={'plan':prepared,'work_dir':str(directory),'voice_enabled':voice,'voice_name':voice_name,'voice_entries':entries,'music_mode':mode}
    if mode=='existing':
        job['music_path']=music_path
    if backend=='software':
        job['software_command']=[sys.executable,str(HERE/'software_h264.py'),lib,'1080','1920','30',str(directory/'video.mp4'),str(directory/'job.json')]
    (directory/'job.json').write_text(json.dumps(job,ensure_ascii=False))
    result=subprocess.run([str(binary),str(directory/'job.json')])
    if result.returncode: raise RuntimeError('Local render failed. Partial diagnostics are in '+str(directory)+'; no completed video is claimed.')
    receipt=load_json(directory/'receipt.json')
    if backend=='software':
        from verify_local_media import verify
        receipt['decoded_media']=verify(directory/'video.mp4',lib,directory)
        measurement=receipt['decoded_media']
    else: measurement=receipt
    frames=round(measurement['duration_seconds']*30)
    if frames!=plan['format']['duration_frames'] or (measurement['width'],measurement['height'])!=(1080,1920):
        raise RuntimeError('Actual exported video does not match planned duration/dimensions.')
    receipt.update(input_digest=key,sha256=digest(directory/'video.mp4'),source_files=sources,media_hashes=media_hashes,voice_requested=voice,production_stage='rendered',
                   output_scope='Local vector animation / supplied images; no text-to-video diffusion model.',
                   pending_checks=['visual_quality','audio_sync','caption_legibility','rights'],plan_validation='passed')
    (directory/'render-receipt.json').write_text(json.dumps(receipt,ensure_ascii=False,indent=2)+'\n')
    print(json.dumps({'video':str(directory/'video.mp4'),'duration_seconds':measurement['duration_seconds'],'receipt':str(directory/'render-receipt.json'),'previews':str(directory/'preview_1.png'),'voice_enabled':voice,'backend':backend},ensure_ascii=False,indent=2))


if __name__=='__main__':
    try: main()
    except (OSError,ValueError,RuntimeError,KeyError) as error: print('Render failed: '+str(error),file=sys.stderr);sys.exit(1)
