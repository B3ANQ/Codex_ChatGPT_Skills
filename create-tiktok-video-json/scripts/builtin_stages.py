#!/usr/bin/env python3
"""Direct local Kokoro/Wan inference, measured paragraph captions and MP4 editing.
No MCP, HTTP service, desktop app connection, account or inference API.
"""
import argparse
import copy
import json
import math
import os
from pathlib import Path
import re
import sys
import wave
from local_common import (LANGUAGES,execute,ffmpeg_exe,fit_scene_frames,fresh_output,
                          local_file,media_info,offline,sha256,write_json,write_pcm)
from validate_video import load_json,validate

SCHEMA=Path(__file__).resolve().parents[1]/'assets/video.schema.json'


def voice_stage(args):
    plan=load_json(args.bundle/'video.json');assets={a['asset_id']:a for a in plan['assets']}
    requested=plan['professional_production']['voice']
    language=plan['language'].lower().replace('_','-');prefix=language.split('-')[0]
    if prefix not in LANGUAGES:raise ValueError('No bundled language mapping; use supported narration or add a reviewed local adapter.')
    lang,default_voice=LANGUAGES[prefix]
    if language=='en-gb':lang,default_voice='en-gb','bf_isabella'
    selected=requested['voice_id'] or default_voice
    engine=None;entries=[];rate=24000;model_hash=None
    for scene in plan['scenes']:
        text=scene['voiceover']['text'].strip();path=args.output/(scene['scene_id']+'.wav')
        asset=assets.get(scene['voiceover']['audio_asset_id'])
        if text and asset and asset['status']=='ready':
            source=local_file(asset['location'],args.media_root)
            execute([ffmpeg_exe(),'-nostdin','-v','error','-n','-protocol_whitelist','file,pipe','-i',source,'-ac','1','-ar',str(rate),'-c:a','pcm_s16le',path])
            with wave.open(str(path),'rb') as f:count=f.getnframes()
            if not count:raise ValueError('Supplied narration is empty.')
            provenance={'source':'supplied_local_audio','source_sha256':sha256(source)}
        elif text:
            if requested['source']=='human_recording':raise ValueError('Human recording requested but actual local audio is missing.')
            if engine is None:
                import numpy as np
                from kokoro_onnx import Kokoro
                model=local_file(str(args.models/'kokoro/kokoro-v1.0.onnx'),Path.cwd())
                voices=local_file(str(args.models/'kokoro/voices-v1.0.bin'),Path.cwd())
                with np.load(str(voices),allow_pickle=False) as inventory:
                    if selected not in inventory.files:raise ValueError('Voice absent from local bundle: '+selected)
                engine=Kokoro(str(model),str(voices));model_hash=sha256(model)
            samples,sr=engine.create(text,voice=selected,speed=args.speed,lang=lang)
            if sr!=rate:raise ValueError('Unexpected Kokoro sample rate; do not silently retime audio.')
            count,peak=write_pcm(path,samples,rate)
            provenance={'source':'local_neural_tts','model':'Kokoro v1.0 ONNX','voice':selected,'peak':peak,'model_sha256':model_hash}
        else:count=0;provenance={'source':'intentional_silence'}
        entries.append({'scene_id':scene['scene_id'],'text':text,'path':str(path) if count else None,
                        'samples':count,'duration_seconds':count/rate,**provenance})
    lengths=fit_scene_frames([s['duration_frames'] for s in plan['scenes']],[v['samples'] for v in entries],rate)
    cursor=0
    with wave.open(str(args.output/'narration.wav'),'wb') as master:
        master.setnchannels(1);master.setsampwidth(2);master.setframerate(rate)
        for entry,length in zip(entries,lengths):
            entry.update(start_frame=cursor,allocated_duration_frames=length)
            if entry['samples']:
                with wave.open(entry['path'],'rb') as source:master.writeframes(source.readframes(source.getnframes()))
            target=round(length*rate/30);master.writeframes(b'\0\0'*(target-entry['samples']));cursor+=length
    write_json(args.output/'voice-report.json',{'sample_rate':rate,'duration_frames':cursor,'voice':selected,'language':lang,
        'segments':entries,'timing_granularity':'measured_paragraph_boundaries','word_alignment':False,
        'naturalness':'pending_listening_review','voice_type':requested['source']})


def timestamp(frame):
    ms=round(frame*1000/30);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def aligned_plan(plan,report):
    plan=copy.deepcopy(plan);cues=[];ids={a['asset_id'] for a in plan['assets']}
    if [s['scene_id'] for s in plan['scenes']] != [e['scene_id'] for e in report['segments']]:
        raise ValueError('Narration scene IDs do not match the plan.')
    for scene,entry in zip(plan['scenes'],report['segments']):
        old_start=scene['start_frame'];old_length=scene['duration_frames']
        scene['start_frame']=entry['start_frame'];scene['duration_frames']=entry['allocated_duration_frames']
        if entry['samples']:
            aid='local_voice_'+scene['scene_id']
            while aid in ids:aid+='_new'
            ids.add(aid);frames=math.ceil(entry['samples']*30/report['sample_rate'])
            plan['assets'].append({'asset_id':aid,'kind':'audio','source':'generated' if entry['source']=='local_neural_tts' else 'user_supplied',
                'status':'ready','rights_status':'needs_clearance','generation_prompt':'Actual local paragraph narration: '+entry['text'],
                'negative_prompt':'','location':entry['path'],'duration_frames':frames,'reference_ids':[]})
            scene['voiceover'].update(audio_asset_id=aid,estimated_duration_frames=frames,timing_status='aligned')
            scene['captions']=[{'start_frame':entry['start_frame'],'end_frame':entry['start_frame']+frames,'text':entry['text']}]
            cues+=scene['captions']
        else:scene['captions']=[]
        for cue in scene['overlays']:
            cue['start_frame']=scene['start_frame']+round((cue['start_frame']-old_start)*scene['duration_frames']/old_length)
            cue['end_frame']=scene['start_frame']+round((cue['end_frame']-old_start)*scene['duration_frames']/old_length)
        visual=next(a for a in plan['assets'] if a['asset_id']==scene['visual_asset_id'])
        if visual['status']=='planned' and visual['kind']=='video':
            visual['duration_frames']=max(visual['duration_frames'],scene['trim_start_frame']+scene['duration_frames'])
    plan['format']['duration_frames']=report['duration_frames']
    errors,warnings=validate(plan,load_json(SCHEMA))
    if errors:raise ValueError('Measured narration requires a plan revision: '+'; '.join(errors))
    return plan,cues,warnings


def alignment_stage(args):
    plan,cues,warnings=aligned_plan(load_json(args.bundle/'video.json'),load_json(args.voice/'voice-report.json'))
    write_json(args.output/'aligned-video.json',plan)
    (args.output/'captions.srt').write_text('\n\n'.join(str(i)+'\n'+timestamp(c['start_frame'])+' --> '+timestamp(c['end_frame'])+'\n'+c['text'] for i,c in enumerate(cues,1))+'\n')
    write_json(args.output/'alignment-report.json',{'granularity':'whole_paragraph','method':'actual segment sample counts',
        'word_timestamps':False,'karaoke':False,'warnings':warnings,'legibility':'pending_preview_review'})


def choose_device(torch,requested,allow_cpu):
    if requested=='auto':requested='cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')
    if requested=='cpu' and not allow_cpu:raise ValueError('CPU-only video inference can be extremely slow. Select --allow-cpu-video deliberately or supply actual local footage.')
    if requested=='cuda' and not torch.cuda.is_available():raise ValueError('CUDA is unavailable.')
    if requested=='mps' and not torch.backends.mps.is_available():raise ValueError('Apple MPS is unavailable.')
    return requested


def encode_generated(path,frames,fps):
    import imageio_ffmpeg
    import numpy as np
    writer=imageio_ffmpeg.write_frames(str(path),frames[0].size,fps=fps,codec='libx264',pix_fmt_in='rgb24',pix_fmt_out='yuv420p',quality=7,macro_block_size=1)
    writer.send(None)
    try:
        for frame in frames:writer.send(np.asarray(frame.convert('RGB'),dtype=np.uint8).tobytes())
    finally:writer.close()


def wan_frame_count(seconds):
    count=4*math.ceil((math.ceil(seconds*16)-1)/4)+1
    if count>161:raise ValueError('Split this long shot before local generation; more than 161 frames requested.')
    return max(5,count)


def visuals_stage(args):
    plan=load_json(args.alignment/'aligned-video.json');assets={a['asset_id']:a for a in plan['assets']};entries=[];pipe=None
    for index,scene in enumerate(plan['scenes']):
        asset=assets[scene['visual_asset_id']];need=(scene['duration_frames']+scene['trim_start_frame'])/30
        if asset['status']=='ready':
            path=local_file(asset['location'],args.media_root)
            if asset['kind']=='video':
                info=media_info(path);duration=info['duration']
                if scene['playback']!='loop' and duration+1/30<need:raise ValueError('Ready footage is too short: '+scene['scene_id'])
                dimensions=list(info['size']);fps=info['fps']
            else:duration=None;dimensions=None;fps=None
            entry={'scene_id':scene['scene_id'],'path':str(path),'kind':asset['kind'],'duration_seconds':duration,
                   'native_size':dimensions,'native_fps':fps,'source':'existing_local_file','sha256':sha256(path)}
        else:
            if args.footage_only:raise ValueError('Ready local footage required: '+scene['scene_id'])
            if asset['kind']!='video':raise ValueError('Wan generates moving video; explicitly revise planned image assets rather than mislabeling media.')
            frames=wan_frame_count(need)
            if pipe is None:
                import torch
                from diffusers import AutoencoderKLWan,WanPipeline,UniPCMultistepScheduler
                root=args.models/'wan';local_file(str(root/'model_index.json'),Path.cwd())
                device=choose_device(torch,args.device,args.allow_cpu_video)
                dtype=torch.bfloat16 if device=='cuda' and torch.cuda.is_bf16_supported() else (torch.float16 if device=='cuda' else torch.float32)
                vae=AutoencoderKLWan.from_pretrained(str(root),subfolder='vae',torch_dtype=torch.float32,local_files_only=True,use_safetensors=True)
                pipe=WanPipeline.from_pretrained(str(root),vae=vae,torch_dtype=dtype,local_files_only=True,use_safetensors=True)
                pipe.scheduler=UniPCMultistepScheduler.from_config(pipe.scheduler.config,flow_shift=3.0)
                pipe.to(device)
                if hasattr(vae,'enable_tiling'):vae.enable_tiling()
            import torch
            prompt=plan['creative']['visual_style']+' '+plan['creative']['global_continuity']+' '+asset['generation_prompt']
            result=pipe(prompt=prompt,negative_prompt=asset['negative_prompt'],height=832,width=480,num_frames=frames,
                        num_inference_steps=args.steps,guidance_scale=5.0,generator=torch.Generator(device='cpu').manual_seed(args.seed+index),output_type='pil')
            path=args.output/(scene['scene_id']+'.mp4');encode_generated(path,result.frames[0],16);info=media_info(path)
            if info['duration']+1/16<need:raise ValueError('Generated clip is shorter than required.')
            entry={'scene_id':scene['scene_id'],'path':str(path),'kind':'video','duration_seconds':info['duration'],
                   'native_size':list(info['size']),'native_fps':info['fps'],'source':'Wan2.1-T2V-1.3B local inference',
                   'seed':args.seed+index,'steps':args.steps,'sha256':sha256(path),'quality':'pending_perceptual_review'}
        entries.append(entry)
    write_json(args.output/'media-manifest.json',{'entries':entries,'external_requests':False,'audio_from_generated_clips':'discarded',
        'note':'Generated 480x832 shots are upscaled/cropped for 1080x1920, not native 1080p generation.'})


def caption_png(path,text,plan,top=False):
    from PIL import Image,ImageDraw,ImageFont
    style=plan['creative']['caption_style'];safe=plan['creative']['safe_area_px']
    image=Image.new('RGBA',(1080,1920),(0,0,0,0));draw=ImageDraw.Draw(image)
    width=1080-safe['left']-safe['right'];family=style['font_family']
    font_paths=[family,'/System/Library/Fonts/Supplemental/Arial.ttf',
        '/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','DejaVuSans.ttf']
    selected=None;lines=[]
    for size in range(int(style['font_size_px']),27,-2):
        font=None
        for candidate in font_paths:
            try:font=ImageFont.truetype(candidate,size);selected=str(candidate);break
            except OSError:continue
        if font is None:raise ValueError('A local scalable font is required; set caption_style.font_family to its path.')
        lines=[];line=''
        for word in text.split():
            proposed=(line+' '+word).strip()
            if draw.textbbox((0,0),proposed,font=font)[2]>width-40 and line:
                lines.append(line);line=word
            else:line=proposed
        if line:lines.append(line)
        if len(lines)<=style['max_lines'] and all(draw.textbbox((0,0),v,font=font)[2]<=width-40 for v in lines):break
    else:raise ValueError('Caption cannot fit legibly in the safe area; shorten or split the paragraph with real timing.')
    line_height=round(size*1.35);height=len(lines)*line_height+32
    y=safe['top'] if top else (round((1920-height)/2) if style['anchor']=='center' else 1920-safe['bottom']-height)
    x=safe['left'];draw.rounded_rectangle((x,y,x+width,y+height),radius=16,fill=style['backing_color'])
    for n,line in enumerate(lines):
        box=draw.textbbox((0,0),line,font=font);tw=box[2]-box[0]
        draw.text((x+(width-tw)/2,y+12+n*line_height),line,font=font,fill=style['text_color'])
    image.save(path)
    return {'font':selected,'font_size_px':size,'lines':len(lines),'path':str(path)}


def clip_command(scene,media,plan,output):
    """Return argv plus previewable caption metadata, without invoking a shell."""
    exe=ffmpeg_exe();path=local_file(media['path'],Path.cwd())
    command=[exe,'-nostdin','-v','error','-n','-filter_complex_threads','1','-protocol_whitelist','file,pipe']
    if media['kind']=='image':command+=['-loop','1','-framerate','30']
    elif scene['playback']=='loop':command+=['-stream_loop','-1']
    if scene['trim_start_frame']:command+=['-ss',str(scene['trim_start_frame']/30)]
    command+=['-i',str(path)]
    filters=['[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1,fps=30,trim=end_frame='+str(scene['duration_frames'])+',setpts=PTS-STARTPTS[v0]']
    index=1;metadata=[]
    for top,cues in ((False,scene['captions']),(True,scene['overlays'])):
        for cue in cues:
            png=output.parent/(scene['scene_id']+'_text_'+str(index)+'.png')
            metadata.append(caption_png(png,cue['text'],plan,top))
            command+=['-loop','1','-framerate','30','-i',str(png)]
            start=(cue['start_frame']-scene['start_frame'])/30;end=(cue['end_frame']-scene['start_frame'])/30
            filters.append(f'[v{index-1}][{index}:v]overlay=0:0:enable=\'gte(t,{start:.6f})*lt(t,{end:.6f})\'[v{index}]')
            index+=1
    last='v'+str(index-1)
    transition=scene['transition_out']
    if transition['type']=='fade_to_black':
        frames=transition['duration_frames'];start=(scene['duration_frames']-frames)/30
        filters.append(f'[{last}]fade=t=out:st={start:.6f}:d={frames/30:.6f}[faded]');last='faded'
    command+=['-filter_complex',';'.join(filters),'-map','['+last+']','-an','-frames:v',str(scene['duration_frames']),
              '-c:v','libx264','-preset','medium','-crf','20','-pix_fmt','yuv420p',str(output)]
    return command,metadata


def assembly_stage(args):
    plan=load_json(args.alignment/'aligned-video.json');manifest=load_json(args.visuals/'media-manifest.json')
    media={e['scene_id']:e for e in manifest['entries']};captions=[];clips=[]
    for scene in plan['scenes']:
        entry=media[scene['scene_id']]
        if sha256(local_file(entry['path'],Path.cwd()))!=entry['sha256']:raise ValueError('Source media changed after validation.')
        target=args.output/(scene['scene_id']+'.mp4')
        command,details=clip_command(scene,entry,plan,target);execute(command)
        info=media_info(target)
        if round(info['duration']*30)!=scene['duration_frames']:raise ValueError('Encoded scene duration mismatch.')
        clips.append(target);captions+=details
    sequence=args.output/'sequence.ffconcat'
    sequence.write_text('ffconcat version 1.0\n'+''.join("file '"+p.name+"'\n" for p in clips))
    output=args.output/'video.mp4';seconds=plan['format']['duration_frames']/30
    argv=[ffmpeg_exe(),'-nostdin','-v','error','-n','-protocol_whitelist','file,pipe','-f','concat','-safe','1','-i',str(sequence),'-i',str(args.voice/'narration.wav')]
    music_id=plan['creative']['music_asset_id'];music=next((a for a in plan['assets'] if a['asset_id']==music_id),None)
    used_music=None
    if music and music['status']=='ready':
        path=local_file(music['location'],args.media_root)
        if plan['creative']['music_loop']:argv+=['-stream_loop','-1']
        argv+=['-protocol_whitelist','file,pipe','-i',str(path)]
        filters=(f'[1:a]aresample=48000,apad,atrim=duration={seconds},loudnorm=I=-16:TP=-1.5:LRA=11,asplit=2[voice][key];'
                 f'[2:a]aresample=48000,apad,atrim=duration={seconds},volume={plan["creative"]["music_gain_db"]}dB,afade=t=out:st={max(0,seconds-1)}:d=1[bed];'
                 '[bed][key]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=250[ducked];'
                 '[voice][ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]')
        used_music={'path':str(path),'sha256':sha256(path),'rights_status':music['rights_status']}
    else:
        filters=f'[1:a]aresample=48000,apad,atrim=duration={seconds},loudnorm=I=-16:TP=-1.5:LRA=11[a]'
    argv+=['-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(seconds),'-movflags','+faststart',str(output)]
    execute(argv);info=media_info(output)
    if info['size']!=(1080,1920) or round(info['duration']*30)!=plan['format']['duration_frames']:raise ValueError('Actual final export dimensions/duration mismatch.')
    write_json(args.output/'render-receipt.json',{'production_stage':'rendered','file':str(output),'sha256':sha256(output),
        'duration_seconds':info['duration'],'fps':info['fps'],'size':list(info['size']),'music':used_music,
        'music_note':'Ready local music mixed with ducking.' if used_music else 'No ready local music was supplied; export contains narration without a music bed.',
        'captions':captions,'caption_granularity':'whole_paragraph_measured','source_manifest':manifest,
        'loudness':'-16 LUFS/-1.5 dBTP are processing targets, not a measured final guarantee.',
        'quality':'pending_perceptual_review','external_requests':False})


def verification_stage(args):
    video=local_file(str(args.assembly/'video.mp4'),Path.cwd());receipt=load_json(args.assembly/'render-receipt.json')
    if sha256(video)!=receipt['sha256']:raise ValueError('Export hash changed.')
    decode=execute([ffmpeg_exe(),'-nostdin','-v','error','-protocol_whitelist','file,pipe','-i',str(video),
        '-map','0:v:0','-map','0:a:0','-f','null','-','-progress','pipe:1','-nostats'])
    frame_values=re.findall(r'^frame=(\d+)',decode.stdout,re.M)
    if not frame_values:raise ValueError('Decoder produced no frame count.')
    count=int(frame_values[-1]);info=media_info(video)
    plan=load_json(args.bundle/'video.json')
    expected=round(receipt['duration_seconds']*30)
    if count!=expected or info['size']!=(1080,1920) or abs(info['fps']-30)>0.01 or not 1800<=count<=2700:
        raise ValueError('Decoded export fails duration/size/frame-rate requirements.')
    import imageio_ffmpeg
    from PIL import Image
    previews=[]
    for i,fraction in enumerate((0.02,0.5,0.97),1):
        reader=imageio_ffmpeg.read_frames(str(video),pix_fmt='rgb24',input_params=['-protocol_whitelist','file,pipe','-ss',str(info['duration']*fraction)])
        try:
            meta=next(reader);data=next(reader);path=args.output/f'preview_{i}.png'
            Image.frombytes('RGB',meta['size'],data).save(path);previews.append(str(path))
        finally:reader.close()
    checks=copy.deepcopy(plan['production']['checks'])
    for check in checks:
        if check['name']=='duration':
            check.update(status='passed',evidence=f'Full local video/audio decode succeeded; {count} video frames at 30 fps, 1080x1920, export SHA-256 {receipt["sha256"]}.')
    write_json(args.output/'quality-report.json',{'status':'rendered_review_pending','decoded_video_frames':count,'checks':checks,'previews':previews,
        'voice_source':plan['professional_production']['voice']['source'],'voice_and_realism_review':'pending','rights_review':'pending',
        'note':'Successful decode and paragraph sample-count timing do not prove natural acting, realistic motion, word alignment or commercial performance.'})


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stage',choices=('voice','alignment','visuals','assembly','verification'))
    for name in ('bundle','output','models'):parser.add_argument('--'+name,type=Path,required=True)
    for name in ('voice','alignment','visuals','assembly'):parser.add_argument('--'+name,type=Path)
    parser.add_argument('--media-root',type=Path,default=Path.cwd())
    parser.add_argument('--speed',type=float,default=1.0)
    parser.add_argument('--device',choices=('auto','cuda','mps','cpu'),default='auto')
    parser.add_argument('--allow-cpu-video',action='store_true');parser.add_argument('--footage-only',action='store_true')
    parser.add_argument('--steps',type=int,default=40);parser.add_argument('--seed',type=int,default=42)
    args=parser.parse_args()
    try:
        if not math.isfinite(args.speed) or not 0.9<=args.speed<=1.1:raise ValueError('Use a natural speech speed in 0.9–1.1; rewrite overlong narration.')
        if not 10<=args.steps<=100:raise ValueError('Inference steps must be between 10 and 100.')
        # No network or local server is needed, including inside the neural libraries.
        offline();args.output=fresh_output(args.output,allow_log=True)
        # The orchestrator owns this log before invoking us; it is not user input.
        globals()[args.stage+'_stage'](args)
        return 0
    except (OSError,ValueError,KeyError,ImportError,RuntimeError) as error:
        print('Local stage blocked: '+str(error),file=sys.stderr);return 1


if __name__=='__main__':sys.exit(main())
