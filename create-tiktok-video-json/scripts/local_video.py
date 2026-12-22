"""Local neural inference and file-based editing. No network clients at runtime."""
import array,copy,hashlib,importlib.util,json,math,os,re,shutil,socket,subprocess,sys,wave
from pathlib import Path
from validate_video import load_json,validate as _validate
ROOT=Path(__file__).resolve().parents[1]
DEFAULT=ROOT/'.runtime'

def validate(plan):
    return _validate(plan,load_json(ROOT/'assets/video.schema.json'))

LANG={'fr':('fr-fr','ff_siwis'),'en':('en-us','af_heart'),'es':('es','ef_dora'),'it':('it','if_sara'),'pt':('pt-br','pf_dora')}


def sha(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for b in iter(lambda:f.read(1024*1024),b''):h.update(b)
    return h.hexdigest()


def save(path,value):Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')


def offline():
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',TOKENIZERS_PARALLELISM='false')
    old=socket.socket
    if getattr(old,'creator_offline',False):return
    class S(old):
        creator_offline=True
        def connect(self,a):
            if self.family in (socket.AF_INET,socket.AF_INET6):raise OSError('Network disabled for local video production.')
            return super().connect(a)
        def connect_ex(self,a):
            if self.family in (socket.AF_INET,socket.AF_INET6):raise OSError('Network disabled for local video production.')
            return super().connect_ex(a)
    socket.socket=S
    def block(*a,**kw):raise OSError('Network disabled for local video production.')
    socket.getaddrinfo=block;socket.create_connection=block


def file_path(value,base):
    if not isinstance(value,str) or not value or '://' in value:raise ValueError('Existing local file required; URLs are forbidden.')
    p=Path(value).expanduser();p=p if p.is_absolute() else base/p
    if not p.is_file():raise ValueError('Missing local file: '+str(p))
    return p.resolve()


def ffmpeg():
    found=os.environ.get('CREATOR_FFMPEG') or shutil.which('ffmpeg')
    if found:return found
    import imageio_ffmpeg
    return imageio_ffmpeg.get_ffmpeg_exe()


def cmd(argv):
    p=subprocess.run([str(s) for s in argv],capture_output=True,text=True)
    if p.returncode:raise ValueError('Local media command failed:\n'+p.stderr[-2500:])
    return p


def info(path):
    import imageio_ffmpeg
    os.environ['IMAGEIO_FFMPEG_EXE']=ffmpeg()
    g=imageio_ffmpeg.read_frames(str(path),input_params=['-protocol_whitelist','file,pipe'])
    try:return next(g)
    finally:g.close()


def pcm(path,samples,rate):
    data=array.array('h');peak=0.0
    for sample in samples:
        v=float(sample)
        if not math.isfinite(v):raise ValueError('Non-finite voice samples.')
        peak=max(peak,abs(v));data.append(round(max(-1,min(1,v))*32767))
    if not data or peak<1e-7:raise ValueError('Empty/silent voice output.')
    if peak>1:raise ValueError('Voice clips; correct the source instead of hiding clipping.')
    if sys.byteorder!='little':data.byteswap()
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(data.tobytes())
    return len(data),peak


def allocation(lengths,counts,rate):
    if len(lengths)!=len(counts):raise ValueError('Scene/audio counts differ.')
    result=[max(a,math.ceil(b*30/rate)+4) for a,b in zip(lengths,counts)]
    if not 1800<=sum(result)<=2700:raise ValueError('Natural speech does not fit 60–90 seconds. Rewrite or split scenes; speech is never cut or unnaturally accelerated.')
    return result


def voice(plan,out,runtime,base,speed=1.0):
    assets={a['asset_id']:a for a in plan['assets']};p=plan['professional_production']['voice']
    language=plan['language'].lower();short=language.split('-')[0]
    if short not in LANG:raise ValueError('Add a reviewed language mapping before synthesis.')
    lang,selected=LANG[short]
    if language=='en-gb':lang,selected='en-gb','bf_isabella'
    selected=p.get('voice_id') or selected
    engine=None;entries=[];rate=24000
    for scene in plan['scenes']:
        text=scene['voiceover']['text'].strip();path=out/(scene['scene_id']+'.wav');a=assets.get(scene['voiceover'].get('audio_asset_id'))
        if text and a and a['status']=='ready':
            source=file_path(a['location'],base)
            cmd([ffmpeg(),'-nostdin','-v','error','-n','-protocol_whitelist','file,pipe','-i',source,'-ac','1','-ar',str(rate),'-c:a','pcm_s16le',path])
            with wave.open(str(path),'rb') as f:n=f.getnframes()
            if not n:raise ValueError('Supplied narration is empty.')
            provenance={'source':'supplied_local_audio','asset_source':a.get('source','user_supplied'),'sha256':sha(source)}
        elif text:
            if p['source']=='human_recording':raise ValueError('A real human recording was requested, but no local recording exists.')
            if engine is None:
                from kokoro_onnx import Kokoro
                model=file_path(str(runtime/'models/kokoro/kokoro-v1.0.onnx'),base)
                voices=file_path(str(runtime/'models/kokoro/voices-v1.0.bin'),base)
                engine=Kokoro(str(model),str(voices))
            samples,sr=engine.create(text,voice=selected,speed=speed,lang=lang)
            if sr!=rate:raise ValueError('Unexpected neural sample rate.')
            n,peak=pcm(path,samples,rate);provenance={'source':'Kokoro local neural TTS','voice':selected,'peak':peak}
        else:n=0;provenance={'source':'intentional_silence'}
        entries.append({'scene_id':scene['scene_id'],'text':text,'path':str(path) if n else None,'samples':n,**provenance})
    lengths=allocation([s['duration_frames'] for s in plan['scenes']],[e['samples'] for e in entries],rate);cursor=0
    with wave.open(str(out/'narration.wav'),'wb') as master:
        master.setnchannels(1);master.setsampwidth(2);master.setframerate(rate)
        for e,n in zip(entries,lengths):
            e.update(start_frame=cursor,duration_frames=n)
            if e['samples']:
                with wave.open(e['path'],'rb') as f:master.writeframes(f.readframes(f.getnframes()))
            master.writeframes(b'\0\0'*(round(n*rate/30)-e['samples']));cursor+=n
    save(out/'voice-report.json',{'sample_rate':rate,'duration_frames':cursor,'entries':entries,'naturalness':'pending listening review'})


def stamp(frame):
    ms=round(frame*1000/30);h,ms=divmod(ms,3600000);m,ms=divmod(ms,60000);s,ms=divmod(ms,1000)
    return f'{h:02}:{m:02}:{s:02},{ms:03}'


def align(plan,out,source):
    plan=copy.deepcopy(plan);r=load_json(source/'voice-report.json');cues=[];ids={a['asset_id'] for a in plan['assets']}
    if [s['scene_id'] for s in plan['scenes']]!=[e['scene_id'] for e in r['entries']]:raise ValueError('Voice scene order mismatch.')
    for s,e in zip(plan['scenes'],r['entries']):
        old=s['start_frame'];length=s['duration_frames'];s.update(start_frame=e['start_frame'],duration_frames=e['duration_frames'])
        if e['samples']:
            aid='local_voice_'+s['scene_id']
            while aid in ids:aid+='_new'
            ids.add(aid);frames=math.ceil(e['samples']*30/r['sample_rate'])
            plan['assets'].append({'asset_id':aid,'kind':'audio','source':e.get('asset_source','generated' if e['source'].startswith('Kokoro') else 'user_supplied'),'status':'ready','rights_status':'needs_clearance','generation_prompt':'Actual local paragraph narration','negative_prompt':'','location':e['path'],'duration_frames':frames,'reference_ids':[]})
            s['voiceover'].update(audio_asset_id=aid,timing_status='aligned',estimated_duration_frames=frames)
            s['captions']=[{'start_frame':e['start_frame'],'end_frame':e['start_frame']+frames,'text':e['text']}];cues+=s['captions']
        else:s['captions']=[]
        for cue in s.get('overlays',[]):
            for k in ('start_frame','end_frame'):cue[k]=s['start_frame']+round((cue[k]-old)*s['duration_frames']/length)
        a=next(a for a in plan['assets'] if a['asset_id']==s['visual_asset_id'])
        if a['status']=='planned' and a['kind']=='video':a['duration_frames']=max(a.get('duration_frames') or 0,s['duration_frames']+s['trim_start_frame'])
    if plan.get('blender_production'):
        scenes={s['scene_id']:s for s in plan['scenes']};assets={a['asset_id']:a for a in plan['assets']}
        for shot in plan['blender_production']['shots']:
            asset=assets[scenes[shot['scene_id']]['visual_asset_id']]
            if asset['status']=='planned':shot['frame_end']=shot['frame_start']+asset['duration_frames']-1
    plan['format']['duration_frames']=r['duration_frames'];errors,_=validate(plan)
    if errors:raise ValueError('; '.join(errors))
    save(out/'aligned-video.json',plan)
    (out/'captions.srt').write_text('\n\n'.join(str(i)+'\n'+stamp(c['start_frame'])+' --> '+stamp(c['end_frame'])+'\n'+c['text'] for i,c in enumerate(cues,1))+'\n')
    save(out/'alignment-report.json',{'method':'actual paragraph sample counts','word_timestamps':False,'karaoke':False})


def device(torch,requested,allow_cpu):
    if requested=='auto':requested='cuda' if torch.cuda.is_available() else ('mps' if torch.backends.mps.is_available() else 'cpu')
    if requested=='cpu' and not allow_cpu:raise ValueError('CPU-only Wan can be extremely slow. Use ready footage or deliberately allow CPU inference.')
    if requested=='cuda' and not torch.cuda.is_available():raise ValueError('CUDA unavailable.')
    if requested=='mps' and not torch.backends.mps.is_available():raise ValueError('MPS unavailable.')
    return requested


def wan_frames(seconds):
    n=max(5,4*math.ceil((math.ceil(seconds*16)-1)/4)+1)
    if n>161:raise ValueError('Split this long shot before Wan generation (>161 frames).')
    return n


def wan_memory_check():
    # This implementation keeps Wan's large text encoder on the selected device.
    # FP32 MPS needs substantially more memory than the 1.3B transformer alone.
    if sys.platform=='darwin':
        total=int(subprocess.check_output(['sysctl','-n','hw.memsize'],text=True))
        if total<32*1024**3:raise ValueError('This direct Wan implementation requires at least 32 GiB unified memory on macOS (not a quality guarantee). Use explicitly selected image_motion or ready local footage on this Mac.')


def visuals(plan,out,runtime,base,footage_only=False,backend='auto',allow_cpu=False,steps=40,seed=42):
    footage_only=footage_only or plan.get('professional_production',{}).get('generation_route')=='blender_mcp'
    assets={a['asset_id']:a for a in plan['assets']};entries=[];pipe=None;image_pipe=None
    for i,s in enumerate(plan['scenes']):
        a=assets[s['visual_asset_id']];need=(s['duration_frames']+s['trim_start_frame'])/30
        if a['status']=='ready':
            path=file_path(a['location'],base)
            if a['kind']=='video':
                meta=info(path)
                if s['playback']!='loop' and meta['duration']+1/30<need:raise ValueError('Ready footage is too short.')
            else:meta={'size':None,'fps':None,'duration':None}
        else:
            if footage_only:raise ValueError('Missing ready local footage: '+s['scene_id'])
            if a['kind']=='image':
                if s['playback']!='still_motion':raise ValueError('Generated image assets require explicit still_motion playback.')
                import torch
                if image_pipe is None:
                    from diffusers import StableDiffusionPipeline
                    root=runtime/'models/sd15';file_path(str(root/'model_index.json'),base)
                    d=device(torch,backend,True)
                    dtype=torch.float16 if d in ('cuda','mps') else torch.float32
                    image_pipe=StableDiffusionPipeline.from_pretrained(str(root),torch_dtype=dtype,variant='fp16',local_files_only=True,use_safetensors=True)
                    if image_pipe.safety_checker is None:raise ValueError('The SD1.5 safety checker must be present in the local snapshot.')
                    image_pipe.to(d);image_pipe.enable_attention_slicing();image_pipe.enable_vae_slicing()
                prompt=a['generation_prompt']
                # CLIP has a small context: do not silently discard most of the shot description.
                tokens=image_pipe.tokenizer(prompt,add_special_tokens=True)['input_ids']
                if len(tokens)>image_pipe.tokenizer.model_max_length:raise ValueError('Image prompt exceeds CLIP token budget; shorten style, continuity and shot description (77 tokens including special tokens).')
                result=image_pipe(prompt=prompt,negative_prompt=a.get('negative_prompt',''),height=768,width=512,num_inference_steps=25,guidance_scale=7.5,generator=torch.Generator(device='cpu').manual_seed(seed+i))
                if result.nsfw_content_detected and any(result.nsfw_content_detected):raise ValueError('Image generation was rejected by the local safety checker; revise the prompt.')
                path=out/(s['scene_id']+'.png');result.images[0].save(path)
                entries.append({'scene_id':s['scene_id'],'path':str(path),'kind':'image','native_size':list(result.images[0].size),'native_fps':None,'duration_seconds':None,'sha256':sha(path),'source':'SD1.5 local generated still; camera zoom only, no human motion or lip sync'})
                continue
            if a['kind']!='video':raise ValueError('Unsupported planned visual type.')
            n=wan_frames(need)
            if pipe is None:
                wan_memory_check()
                import torch
                from diffusers import AutoencoderKLWan,WanPipeline,UniPCMultistepScheduler
                root=runtime/'models/wan';file_path(str(root/'model_index.json'),base);d=device(torch,backend,allow_cpu)
                dtype=torch.bfloat16 if d=='cuda' and torch.cuda.is_bf16_supported() else (torch.float16 if d=='cuda' else torch.float32)
                vae=AutoencoderKLWan.from_pretrained(str(root),subfolder='vae',torch_dtype=torch.float32,local_files_only=True,use_safetensors=True)
                pipe=WanPipeline.from_pretrained(str(root),vae=vae,torch_dtype=dtype,local_files_only=True,use_safetensors=True)
                pipe.scheduler=UniPCMultistepScheduler.from_config(pipe.scheduler.config,flow_shift=3.0);pipe.to(d)
                if hasattr(vae,'enable_tiling'):vae.enable_tiling()
            import torch,imageio_ffmpeg,numpy as np
            prompt=plan.get('creative',{}).get('visual_style','')+' '+plan.get('creative',{}).get('global_continuity','')+' '+a['generation_prompt']
            frames=pipe(prompt=prompt,negative_prompt=a.get('negative_prompt',''),height=832,width=480,num_frames=n,num_inference_steps=steps,guidance_scale=5.0,generator=torch.Generator(device='cpu').manual_seed(seed+i),output_type='pil').frames[0]
            path=out/(s['scene_id']+'.mp4');w=imageio_ffmpeg.write_frames(str(path),frames[0].size,fps=16,codec='libx264',quality=7,macro_block_size=1);w.send(None)
            try:
                for f in frames:w.send(np.asarray(f.convert('RGB'),dtype=np.uint8).tobytes())
            finally:w.close()
            meta=info(path)
            if meta['duration']+1/16<need:raise ValueError('Generated source is too short.')
        entries.append({'scene_id':s['scene_id'],'path':str(path),'kind':a['kind'],'native_size':meta['size'],'native_fps':meta['fps'],'duration_seconds':meta['duration'],'sha256':sha(path),'source':'existing local media' if a['status']=='ready' else 'Wan2.1 local generation'})
    save(out/'media-manifest.json',{'entries':entries,'note':'Wan sources: 480x832/16 fps. SD1.5 sources: 512x768 stills with camera zoom. Delivery is cropped/upscaled to 1080x1920/30 fps, not native 1080p generation. No identity-lock or lip-sync guarantee.'})


def caption(path,text,plan,top=False):
    from PIL import Image,ImageDraw,ImageFont
    c=plan.get('creative',{});style=c.get('caption_style',{});safe=c.get('safe_area_px',{'left':90,'right':180,'top':160,'bottom':340})
    im=Image.new('RGBA',(1080,1920),(0,0,0,0));draw=ImageDraw.Draw(im);width=1080-safe['left']-safe['right'];selected=None
    choices=[style.get('font_family','Inter'),'/System/Library/Fonts/Supplemental/Arial.ttf','/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf','DejaVuSans.ttf']
    for size in range(int(style.get('font_size_px',56)),27,-2):
        font=None
        for candidate in choices:
            try:font=ImageFont.truetype(candidate,size);selected=str(candidate);break
            except OSError:continue
        if font is None:raise ValueError('A local scalable font file is required.')
        lines=[];line=''
        for word in text.split():
            value=(line+' '+word).strip()
            if draw.textbbox((0,0),value,font=font)[2]>width-40 and line:lines.append(line);line=word
            else:line=value
        if line:lines.append(line)
        if len(lines)<=style.get('max_lines',2) and all(draw.textbbox((0,0),s,font=font)[2]<=width-40 for s in lines):break
    else:raise ValueError('Caption cannot fit legibly. Shorten text or use true finer timing; do not fabricate word timing.')
    lh=round(size*1.35);height=len(lines)*lh+32;y=safe['top'] if top else 1920-safe['bottom']-height;x=safe['left']
    if not top and style.get('anchor')=='center':y=round((1920-height)/2)
    draw.rounded_rectangle((x,y,x+width,y+height),radius=16,fill=style.get('backing_color','#101010'))
    for n,line in enumerate(lines):
        b=draw.textbbox((0,0),line,font=font);tw=b[2]-b[0]
        draw.text((x+(width-tw)/2,y+12+n*lh),line,font=font,fill=style.get('text_color','#FFFFFF'))
    im.save(path);return {'font':selected,'font_size_px':size,'lines':len(lines)}


def encode_shot(scene,entry,plan,out):
    args=[ffmpeg(),'-nostdin','-v','error','-n','-filter_complex_threads','1','-protocol_whitelist','file,pipe']
    if entry['kind']=='image':args+=['-loop','1','-framerate','30']
    elif scene['playback']=='loop':args+=['-stream_loop','-1']
    if scene['trim_start_frame']:args+=['-ss',str(scene['trim_start_frame']/30)]
    args+=['-i',entry['path']]
    motion=''
    if entry['kind']=='image' and scene['playback']=='still_motion':
        denominator=max(1,scene['duration_frames']-1)
        motion=f",zoompan=z='1+0.06*on/{denominator}':x='iw/2-iw/zoom/2':y='ih/2-ih/zoom/2':d=1:s=1080x1920:fps=30"
    filters=[f'[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,setsar=1{motion},fps=30,trim=end_frame={scene["duration_frames"]},setpts=PTS-STARTPTS[v0]'];i=1;metadata=[]
    for top,cues in ((False,scene.get('captions',[])),(True,scene.get('overlays',[]))):
        for cue in cues:
            png=out.parent/(scene['scene_id']+'_text_'+str(i)+'.png');metadata.append(caption(png,cue['text'],plan,top));args+=['-loop','1','-framerate','30','-i',str(png)]
            start=(cue['start_frame']-scene['start_frame'])/30;end=(cue['end_frame']-scene['start_frame'])/30
            filters.append(f'[v{i-1}][{i}:v]overlay=0:0:enable=\'gte(t,{start:.6f})*lt(t,{end:.6f})\'[v{i}]');i+=1
    last='v'+str(i-1);t=scene.get('transition_out',{})
    if t.get('type')=='fade_to_black':
        n=t['duration_frames'];filters.append(f'[{last}]fade=t=out:st={(scene["duration_frames"]-n)/30:.6f}:d={n/30:.6f}[faded]');last='faded'
    args+=['-filter_complex',';'.join(filters),'-map','['+last+']','-an','-r','30','-fps_mode','cfr','-frames:v',str(scene['duration_frames']),'-c:v','libx264','-preset','fast','-crf','20','-pix_fmt','yuv420p',str(out)]
    cmd(args);return metadata


def assemble(plan,out,voice_dir,visual_dir,base):
    manifest=load_json(visual_dir/'media-manifest.json');media={e['scene_id']:e for e in manifest['entries']};details=[];clips=[]
    for s in plan['scenes']:
        entry=media[s['scene_id']]
        if sha(entry['path'])!=entry['sha256']:raise ValueError('Source media changed.')
        path=out/(s['scene_id']+'.mp4');details+=encode_shot(s,entry,plan,path)
        if round(info(path)['duration']*30)!=s['duration_frames']:raise ValueError('Encoded scene duration mismatch.')
        clips.append(path)
    sequence=out/'sequence.ffconcat';sequence.write_text('ffconcat version 1.0\n'+''.join("file '"+p.name+"'\n" for p in clips));seconds=plan['format']['duration_frames']/30
    argv=[ffmpeg(),'-nostdin','-v','error','-n','-protocol_whitelist','file,pipe','-f','concat','-safe','1','-i',str(sequence),'-i',str(voice_dir/'narration.wav')]
    musicid=plan.get('creative',{}).get('music_asset_id');music=next((a for a in plan['assets'] if a['asset_id']==musicid),None);used=None
    if music and music['status']=='ready':
        path=file_path(music['location'],base)
        if plan['creative'].get('music_loop'):argv+=['-stream_loop','-1']
        argv+=['-protocol_whitelist','file,pipe','-i',str(path)]
        filters=(f'[1:a]aresample=48000,apad,atrim=duration={seconds},loudnorm=I=-16:TP=-1.5:LRA=11,asplit=2[voice][key];'
            f'[2:a]aresample=48000,apad,atrim=duration={seconds},volume={plan["creative"].get("music_gain_db",-22)}dB[bed];'
            '[bed][key]sidechaincompress=threshold=0.02:ratio=6:attack=20:release=250[ducked];'
            '[voice][ducked]amix=inputs=2:duration=first:normalize=0,alimiter=limit=0.95[a]')
        used={'path':str(path),'sha256':sha(path)}
    else:filters=f'[1:a]aresample=48000,apad,atrim=duration={seconds},loudnorm=I=-16:TP=-1.5:LRA=11[a]'
    path=out/'video.mp4';argv+=['-filter_complex',filters,'-map','0:v:0','-map','[a]','-c:v','copy','-c:a','aac','-b:a','192k','-t',str(seconds),'-movflags','+faststart',str(path)];cmd(argv);meta=info(path)
    if meta['size']!=(1080,1920) or round(meta['duration']*30)!=plan['format']['duration_frames']:raise ValueError('Actual final export mismatch.')
    save(out/'render-receipt.json',{'stage':'rendered','file':str(path),'sha256':sha(path),'duration_frames':plan['format']['duration_frames'],'duration_seconds':meta['duration'],'fps':meta['fps'],'size':meta['size'],'music':used,
        'music_note':'Ready local music mixed.' if used else 'No ready local music was supplied; narration-only soundtrack.',
        'caption_rendering':details,'caption_timing':'measured whole paragraphs, not word alignment','quality':'pending perceptual review','source_manifest':manifest})


def verify_export(plan,out,assembly):
    path=assembly/'video.mp4';receipt=load_json(assembly/'render-receipt.json')
    if sha(path)!=receipt['sha256']:raise ValueError('Export hash changed.')
    p=cmd([ffmpeg(),'-nostdin','-v','error','-protocol_whitelist','file,pipe','-i',str(path),'-map','0:v:0','-map','0:a:0','-f','null','-','-progress','pipe:1','-nostats'])
    frames=re.findall(r'^frame=(\d+)',p.stdout,re.M)
    if not frames or int(frames[-1])!=receipt['duration_frames']:raise ValueError('Actual decoded frame count mismatch.')
    meta=info(path)
    if meta['size']!=(1080,1920) or abs(meta['fps']-30)>0.01:raise ValueError('Actual size/frame-rate mismatch.')
    import imageio_ffmpeg
    from PIL import Image
    previews=[]
    for i,fraction in enumerate((0.02,0.5,0.97),1):
        g=imageio_ffmpeg.read_frames(str(path),pix_fmt='rgb24',input_params=['-protocol_whitelist','file,pipe','-ss',str(meta['duration']*fraction)])
        try:
            m=next(g);raw=next(g);preview=out/f'preview_{i}.png';Image.frombytes('RGB',m['size'],raw).save(preview);previews.append(str(preview))
        finally:g.close()
    checks=copy.deepcopy(plan.get('production',{}).get('checks',[]))
    for c in checks:
        if c['name']=='duration':c.update(status='passed',evidence=f'Full local audio/video decode: {frames[-1]} frames at 30 fps; 1080x1920; SHA256 '+receipt['sha256'])
    save(out/'quality-report.json',{'stage':'rendered_review_pending','decoded_video_frames':int(frames[-1]),'previews':previews,'checks':checks,'note':'Decode success does not prove natural acting, realistic motion, rights clearance or social performance.'})


def readiness(plan,runtime,base,footage_only=False):
    errors,warnings=validate(plan)
    if errors:return {'ready_to_run':False,'missing':errors,'warnings':warnings,'inference_tested':False}
    blender_route=plan.get('professional_production',{}).get('generation_route')=='blender_mcp'
    footage_only=footage_only or blender_route
    missing=[];assets={a['asset_id']:a for a in plan.get('assets',[])}
    if not plan.get('professional_production'):missing.append('Professional profile required.')
    modules=['PIL','imageio_ffmpeg'];needvoice=any(s['voiceover']['text'].strip() and not (assets.get(s['voiceover'].get('audio_asset_id'),{}).get('status')=='ready') for s in plan.get('scenes',[]))
    planned=[assets[s['visual_asset_id']] for s in plan.get('scenes',[]) if assets[s['visual_asset_id']]['status']!='ready']
    if needvoice:
        modules+=['kokoro_onnx','numpy']
        for n in ('kokoro-v1.0.onnx','voices-v1.0.bin'):
            if not (runtime/'models/kokoro'/n).is_file():missing.append('Missing Kokoro file: '+n)
    if planned:
        if footage_only:missing.append('Render Blender MCP shots and register actual local clips before offline assembly.' if blender_route else 'Some visual assets are not ready local footage.')
        else:
            modules+=['torch','diffusers','transformers']
            if any(a['kind']=='video' for a in planned):
                if not (runtime/'models/wan/model_index.json').is_file():missing.append('Missing local Wan snapshot.')
                try:wan_memory_check()
                except ValueError as e:missing.append(str(e))
            if any(a['kind']=='image' for a in planned):
                if not (runtime/'models/sd15/model_index.json').is_file():missing.append('Missing local SD1.5 snapshot for explicit image_motion.')
    for m in set(modules):
        if importlib.util.find_spec(m) is None:missing.append('Missing local Python library: '+m)
    return {'ready_to_run':not missing,'missing':missing,'warnings':warnings,'inference_tested':False,'runtime':str(runtime),'runtime_network':'No IP sockets or API/server clients; FFmpeg uses local files only.'}


def run(plan,runtime,base,out,footage_only=False,backend='auto',allow_cpu=False,speed=1.0):
    report=readiness(plan,runtime,base,footage_only)
    if not report['ready_to_run']:raise ValueError('; '.join(report['missing']))
    # Include source media, code, package versions and every present model file in the cache identity.
    import importlib.metadata
    media={str(file_path(a['location'],base)):sha(file_path(a['location'],base)) for a in plan['assets'] if a['status']=='ready'}
    model_hashes={str(p.relative_to(runtime)):sha(p) for p in (runtime/'models').rglob('*') if p.is_file() and '.cache' not in p.parts}
    versions={n:importlib.metadata.version(n) for n in ('Pillow','imageio-ffmpeg')}
    for name in ('kokoro-onnx','numpy','onnxruntime','torch','diffusers','transformers'):
        try:versions[name]=importlib.metadata.version(name)
        except importlib.metadata.PackageNotFoundError:pass
    versions['ffmpeg_sha256']=sha(ffmpeg())
    fingerprint=hashlib.sha256(json.dumps({'plan':plan,'media':media,'models':model_hashes,'code':sha(__file__),'validator':sha(Path(__file__).with_name('validate_video.py')),'versions':versions,'footage_only':footage_only,'device':backend,'allow_cpu':allow_cpu,'speed':speed},sort_keys=True).encode()).hexdigest()
    statefile=out/'pipeline-state.json'
    if out.exists():
        if not statefile.is_file():raise ValueError('Existing user output preserved. Choose a new revision.')
        state=load_json(statefile)
        if state['input_digest']!=fingerprint:raise ValueError('Inputs changed. Preserve this revision and use a new output directory.')
        if not (out/'video.json').is_file() or sha(out/'video.json')!=state.get('source_sha256'):raise ValueError('Saved source JSON changed; preserve it and use a new revision.')
    else:
        out.mkdir(parents=True);state={'input_digest':fingerprint,'stages':{},'status':'prepared'};save(out/'video.json',plan);state['source_sha256']=sha(out/'video.json');save(statefile,state)
    completed={}
    outputs={'voice':['narration.wav','voice-report.json'],'alignment':['aligned-video.json','captions.srt','alignment-report.json'],'visuals':['media-manifest.json'],'assembly':['video.mp4','render-receipt.json'],'verification':['quality-report.json','preview_1.png','preview_2.png','preview_3.png']}
    for stage in outputs:
        attempts=state['stages'].setdefault(stage,[]);last=attempts[-1] if attempts else None
        if last and last['status']=='completed':
            directory=out/last['directory']
            if not all((directory/n).is_file() and sha(directory/n)==h for n,h in last['hashes'].items()):raise ValueError('Completed stage changed. Choose a new revision.')
            completed[stage]=directory;continue
        directory=out/stage/f'attempt_{len(attempts)+1:03}';directory.mkdir(parents=True);entry={'directory':str(directory.relative_to(out)),'status':'running'};attempts.append(entry);save(statefile,state)
        print('Local stage:',stage,flush=True)
        try:
            if stage=='voice':voice(plan,directory,runtime,base,speed)
            elif stage=='alignment':align(plan,directory,completed['voice'])
            elif stage=='visuals':visuals(load_json(completed['alignment']/'aligned-video.json'),directory,runtime,base,footage_only,backend,allow_cpu)
            elif stage=='assembly':assemble(load_json(completed['alignment']/'aligned-video.json'),directory,completed['voice'],completed['visuals'],base)
            else:verify_export(plan,directory,completed['assembly'])
            if not all((directory/n).is_file() and (directory/n).stat().st_size for n in outputs[stage]):raise ValueError('Stage did not produce its expected files.')
            # Hash all stage files, including audio/clips used by later stages, not just manifest declarations.
            entry.update(status='completed',hashes={str(p.relative_to(directory)):sha(p) for p in directory.rglob('*') if p.is_file()})
            completed[stage]=directory;save(statefile,state)
        except Exception as e:
            entry.update(status='failed',error=str(e));state['status']='blocked';save(statefile,state);raise
    state['status']='rendered_review_pending';save(statefile,state)
    return {'status':state['status'],'video':str(completed['assembly']/'video.mp4'),'quality_report':str(completed['verification']/'quality-report.json')}
