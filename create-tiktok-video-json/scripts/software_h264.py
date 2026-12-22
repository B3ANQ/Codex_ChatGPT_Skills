#!/usr/bin/env python3
"""Optional offline H.264 fallback using installed FFmpeg 8 shared libraries.
No libraries are bundled or downloaded. Public ABI prefixes are version-guarded.
Reference: https://ffmpeg.org/doxygen/8.0/structAVFrame.html
"""
import ctypes as C
import re
import struct as S
import sys
from pathlib import Path

P = C.POINTER(C.c_uint8)
class Rational(C.Structure):
    _fields_ = [('num', C.c_int), ('den', C.c_int)]
class Frame(C.Structure):
    _fields_ = [('data', P * 8), ('linesize', C.c_int * 8), ('extended_data', C.POINTER(P)),
                ('width', C.c_int), ('height', C.c_int), ('nb_samples', C.c_int),
                ('format', C.c_int), ('pict_type', C.c_int), ('sample_aspect_ratio', Rational), ('pts', C.c_int64)]
class Packet(C.Structure):
    _fields_ = [('buf', C.c_void_p), ('pts', C.c_int64), ('dts', C.c_int64), ('data', P), ('size', C.c_int)]

def function(lib, name, result, *args):
    f = getattr(lib, name); f.restype = result; f.argtypes = list(args); return f

def box(tag, data):
    return S.pack('>I4s', len(data) + 8, tag.encode()) + data

def full(tag, data, flags=0):
    return box(tag, S.pack('>I', flags) + data)

def mux(path, samples, sps, pps, width, height, fps, audio=None):
    if not samples or not sps or not pps:
        raise RuntimeError('Encoder returned no valid H.264 sequence.')
    u32 = lambda *values: S.pack('>' + 'I' * len(values), *values)
    matrix = u32(0x10000, 0, 0, 0, 0x10000, 0, 0, 0, 0x40000000)
    count = len(samples)
    ftyp = box('ftyp', b'isom' + u32(512) + b'isomiso2avc1mp41')
    config = bytes([1, sps[1], sps[2], sps[3], 255, 225]) + S.pack('>H', len(sps)) + sps + bytes([1]) + S.pack('>H', len(pps)) + pps
    avc1 = box('avc1', b'\0' * 6 + S.pack('>H', 1) + b'\0' * 16 + S.pack('>HH', width, height) + u32(0x480000, 0x480000, 0) + S.pack('>H', 1) + b'\0' * 32 + S.pack('>HH', 24, 65535) + box('avcC', config))
    sizes = [len(item[0]) for item in samples]
    keys = [index + 1 for index, (_, key) in enumerate(samples) if key]
    stbl = box('stbl', full('stsd', u32(1) + avc1) + full('stts', u32(1, count, 1)) +
               full('stsc', u32(1, 1, count, 1)) + full('stsz', u32(0, count, *sizes)) +
               full('stco', u32(1, len(ftyp) + 8)) + full('stss', u32(len(keys), *keys)))
    dinf = box('dinf', full('dref', u32(1) + full('url ', b'', 1)))
    minf = box('minf', full('vmhd', b'\0' * 8, 1) + dinf + stbl)
    mdhd = full('mdhd', u32(0, 0, fps, count) + S.pack('>HH', 0x55c4, 0))
    hdlr = full('hdlr', u32(0) + b'vide' + b'\0' * 12 + b'Video\0')
    tkhd = full('tkhd', u32(0, 0, 1, 0, count) + b'\0' * 8 + b'\0' * 8 + matrix + u32(width << 16, height << 16), 7)
    mvhd = full('mvhd', u32(0, 0, fps, count, 0x10000) + S.pack('>HH', 0x100, 0) + b'\0' * 8 + matrix + b'\0' * 24 + u32(3 if audio else 2))
    video_trak = box('trak', tkhd + box('mdia', mdhd + hdlr + minf))
    audio_trak = b''
    if audio:
        def desc(tag, data):
            size = len(data); encoded = [size & 127]; size >>= 7
            while size: encoded.insert(0, (size & 127) | 128); size >>= 7
            return bytes([tag, *encoded]) + data
        config = desc(4, bytes([0x40, 0x15]) + b'\0' * 3 + u32(128000,128000) + desc(5, bytes([0x12,0x08])))
        esds = full('esds', desc(3, S.pack('>HB',2,0) + config + desc(6,b'\x02')))
        mp4a = box('mp4a', b'\0'*6 + S.pack('>H',1) + b'\0'*8 + S.pack('>HHHHI',1,16,0,0,44100<<16) + esds)
        astbl = box('stbl', full('stsd',u32(1)+mp4a) + full('stts',u32(1,len(audio),1024)) + full('stsc',u32(1,1,len(audio),1)) + full('stsz',u32(0,len(audio),*[len(a) for a in audio])) + full('stco',u32(1,len(ftyp)+8+sum(sizes))))
        aminf = box('minf',full('smhd',b'\0'*4)+dinf+astbl)
        amdhd = full('mdhd',u32(0,0,44100,len(audio)*1024)+S.pack('>HH',0x55c4,0))
        ahdlr = full('hdlr',u32(0)+b'soun'+b'\0'*12+b'Audio\0')
        atkhd = full('tkhd',u32(0,0,2,0,count)+b'\0'*8+S.pack('>hhhh',0,0,0x100,0)+matrix+u32(0,0),7)
        edit = box('edts',full('elst',u32(1,count,1024)+S.pack('>hh',1,0)))
        audio_trak = box('trak',atkhd+edit+box('mdia',amdhd+ahdlr+aminf))
    moov = box('moov', mvhd + video_trak + audio_trak)
    with Path(path).open('xb') as stream:
        stream.write(ftyp); stream.write(S.pack('>I4s', sum(sizes) + sum(len(a) for a in (audio or [])) + 8, b'mdat'))
        for data, _ in samples: stream.write(data)
        for data in audio or []: stream.write(data)
        stream.write(moov)

def encode(directory, width, height, fps, output, job_path=None):
    root = Path(directory)
    libs = {}
    for name in ('avutil', 'swresample', 'x264', 'avcodec', 'swscale'):
        path = root / ('lib' + name + '.dylib')
        if path.exists(): libs[name] = C.CDLL(str(path), mode=C.RTLD_GLOBAL)
    util, codec, scale = libs['avutil'], libs['avcodec'], libs['swscale']
    version = function(util, 'avutil_version', C.c_uint)() >> 16
    codec_version = function(codec, 'avcodec_version', C.c_uint)() >> 16
    if (version, codec_version) != (60, 62):
        raise RuntimeError('Software fallback supports libavutil 60 / libavcodec 62 only; use the native backend or a supported local runtime.')
    function(util, 'av_log_set_level', None, C.c_int)(16)
    check = lambda n: n if n >= 0 else (_ for _ in ()).throw(RuntimeError('FFmpeg library error ' + str(n)))
    find = function(codec, 'avcodec_find_encoder_by_name', C.c_void_p, C.c_char_p)
    encoder = find(b'libx264')
    if not encoder: raise RuntimeError('This local codec runtime has no libx264 encoder.')
    alloc = function(codec, 'avcodec_alloc_context3', C.c_void_p, C.c_void_p)
    ctx = alloc(encoder)
    setopt = function(util, 'av_opt_set', C.c_int, C.c_void_p, C.c_char_p, C.c_char_p, C.c_int)
    for key, value in [('video_size', str(width)+'x'+str(height)), ('pixel_format', 'yuv420p'), ('time_base','1/'+str(fps)), ('bf','0'), ('threads','2'), ('preset','ultrafast'), ('tune','zerolatency'), ('crf','21')]:
        check(setopt(ctx, key.encode(), value.encode(), 1))
    check(function(codec, 'avcodec_open2', C.c_int, C.c_void_p, C.c_void_p, C.c_void_p)(ctx, encoder, None))
    frame_ptr = function(util, 'av_frame_alloc', C.c_void_p)()
    frame = C.cast(frame_ptr, C.POINTER(Frame)).contents
    pix = function(util, 'av_get_pix_fmt', C.c_int, C.c_char_p)
    frame.width, frame.height, frame.format = width, height, pix(b'yuv420p')
    check(function(util, 'av_frame_get_buffer', C.c_int, C.c_void_p, C.c_int)(frame_ptr, 32))
    get_scale = function(scale, 'sws_getContext', C.c_void_p, C.c_int, C.c_int, C.c_int, C.c_int, C.c_int, C.c_int, C.c_int, C.c_void_p, C.c_void_p, C.c_void_p)
    scaler = get_scale(width,height,pix(b'argb'),width,height,pix(b'yuv420p'),2,None,None,None)
    if not scaler: raise RuntimeError('Cannot initialize pixel conversion.')
    convert = function(scale, 'sws_scale', C.c_int, C.c_void_p, C.POINTER(P), C.POINTER(C.c_int), C.c_int, C.c_int, C.POINTER(P), C.POINTER(C.c_int))
    packet = function(codec, 'av_packet_alloc', C.c_void_p)()
    packet_prefix = C.cast(packet, C.POINTER(Packet)).contents
    send = function(codec, 'avcodec_send_frame', C.c_int, C.c_void_p, C.c_void_p)
    receive = function(codec, 'avcodec_receive_packet', C.c_int, C.c_void_p, C.c_void_p)
    unref = function(codec, 'av_packet_unref', None, C.c_void_p)
    samples = []; params = {}
    def drain():
        while True:
            status = receive(ctx, packet)
            if status in (-35, -11, -541478725): break
            check(status)
            payload = C.string_at(packet_prefix.data, packet_prefix.size)
            units = [u for u in re.split(b'\x00\x00(?:\x00)?\x01', payload) if u]
            for unit in units:
                if unit[0] & 31 in (7, 8): params[unit[0] & 31] = unit
            content = [u for u in units if u[0] & 31 not in (7, 8, 9)]
            if content: samples.append((b''.join(S.pack('>I',len(u))+u for u in content), any(u[0]&31 == 5 for u in units)))
            unref(packet)
    index = 0
    try:
        while True:
            raw = sys.stdin.buffer.read(width * height * 4)
            if not raw: break
            if len(raw) != width*height*4: raise RuntimeError('Incomplete raw video frame.')
            check(function(util,'av_frame_make_writable',C.c_int,C.c_void_p)(frame_ptr))
            buf = (C.c_uint8 * len(raw)).from_buffer_copy(raw)
            pointers = (P * 8)(); pointers[0] = C.cast(buf,P)
            strides = (C.c_int * 8)(); strides[0] = width*4
            check(convert(scaler,pointers,strides,0,height,frame.data,frame.linesize))
            frame.pts = index; check(send(ctx,frame_ptr)); drain(); index += 1
        check(send(ctx,None)); drain()
        if len(samples) != index: raise RuntimeError('Encoder frame count mismatch.')
        audio = encode_audio(util,codec,job_path,index/fps) if job_path else None
        mux(output,samples,params.get(7),params.get(8),width,height,fps,audio)
    finally:
        function(codec,'av_packet_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(packet)))
        function(util,'av_frame_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(frame_ptr)))
        function(codec,'avcodec_free_context',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(ctx)))
        function(scale,'sws_freeContext',None,C.c_void_p)(scaler)

class ChannelLayout(C.Structure):
    _fields_ = [('order',C.c_int),('nb_channels',C.c_int),('mask',C.c_uint64),('opaque',C.c_void_p)]
class AudioFrame(C.Structure):
    _fields_ = Frame._fields_ + [('pkt_dts',C.c_int64),('time_base',Rational),('quality',C.c_int),('opaque',C.c_void_p),('repeat_pict',C.c_int),('sample_rate',C.c_int),('buf',C.c_void_p*8),('extended_buf',C.c_void_p),('nb_extended_buf',C.c_int),('side_data',C.c_void_p),('nb_side_data',C.c_int),('flags',C.c_int),('color_range',C.c_int),('color_primaries',C.c_int),('color_trc',C.c_int),('colorspace',C.c_int),('chroma_location',C.c_int),('best_effort_timestamp',C.c_int64),('metadata',C.c_void_p),('decode_error_flags',C.c_int),('hw_frames_ctx',C.c_void_p),('opaque_ref',C.c_void_p),('crop_top',C.c_size_t),('crop_bottom',C.c_size_t),('crop_left',C.c_size_t),('crop_right',C.c_size_t),('private_ref',C.c_void_p),('ch_layout',ChannelLayout)]

def encode_audio(util, codec, job_path, seconds):
    import array, json, math, wave
    job=json.loads(Path(job_path).read_text()); plan=job['plan']
    if job.get('music_mode')=='none' and not job.get('voice_entries'): return None
    count=round(seconds*44100); mix=array.array('f',[0])*count
    gain=10**(plan['creative']['music_gain_db']/20)
    if job.get('music_mode','synthesized')=='synthesized':
        chords=((130.8128,164.8138,195.9977),(110,130.8128,164.8138),(87.3071,110,130.8128),(97.9989,123.4708,146.8324))
        for i in range(count):
            t=i/44100; chord=chords[int(t/8)%4]; edge=min(1,t/1.5,(seconds-t)/1.5)
            mix[i]=sum(math.sin(2*math.pi*f*t) for f in chord)/3*0.25*edge*gain
    entries=list(job.get('voice_entries',[]))
    if job.get('music_mode')=='existing': entries.append({'path':job['music_path'],'start_seconds':0,'gain':gain,'loop':plan['creative']['music_loop']})
    for entry in entries:
        with wave.open(entry['path'],'rb') as wav:
            if wav.getsampwidth()!=2 or wav.getnchannels() not in (1,2): raise RuntimeError('Local audio must be 16-bit mono/stereo PCM WAV.')
            channels,rate=wav.getnchannels(),wav.getframerate()
            pcm=array.array('h',wav.readframes(wav.getnframes()))
            if sys.byteorder!='little': pcm.byteswap()
        length=len(pcm)//channels
        if not length: raise RuntimeError('Empty local audio.')
        start=round(entry['start_seconds']*44100); duration=round(length/rate*44100)
        stop=count if entry.get('loop') else min(count,start+duration)
        for i in range(start,stop):
            source=min(length-1,int((i-start)*rate/44100)%length)
            mix[i]+=sum(pcm[source*channels+c] for c in range(channels))/(channels*32768)*entry.get('gain',1)
    peak=max(abs(v) for v in mix) if mix else 0
    if peak>0.95:
        factor=0.95/peak
        for i in range(count): mix[i]*=factor
    raw=array.array('h',(max(-32767,min(32767,round(v*32767))) for v in mix))
    if sys.byteorder!='little': raw.byteswap()
    with wave.open(str(Path(job['work_dir'])/'soundtrack.wav'),'wb') as wav:
        wav.setnchannels(1);wav.setsampwidth(2);wav.setframerate(44100);wav.writeframes(raw.tobytes())
    find=function(codec,'avcodec_find_encoder_by_name',C.c_void_p,C.c_char_p)
    encoder=find(b'aac'); ctx=function(codec,'avcodec_alloc_context3',C.c_void_p,C.c_void_p)(encoder)
    setopt=function(util,'av_opt_set',C.c_int,C.c_void_p,C.c_char_p,C.c_char_p,C.c_int)
    def checked(status):
        if status<0: raise RuntimeError('AAC encoding error '+str(status))
    for k,v in [('ar','44100'),('ch_layout','mono'),('b','128000'),('time_base','1/44100')]: checked(setopt(ctx,k.encode(),v.encode(),1))
    class Parameters(C.Structure):
        _fields_=[('codec_type',C.c_int),('codec_id',C.c_int),('codec_tag',C.c_uint32),('extradata',C.c_void_p),('extradata_size',C.c_int),('coded_side_data',C.c_void_p),('nb_coded_side_data',C.c_int),('format',C.c_int)]
    params=function(codec,'avcodec_parameters_alloc',C.c_void_p)()
    checked(function(codec,'avcodec_parameters_from_context',C.c_int,C.c_void_p,C.c_void_p)(params,ctx))
    C.cast(params,C.POINTER(Parameters)).contents.format=function(util,'av_get_sample_fmt',C.c_int,C.c_char_p)(b'fltp')
    checked(function(codec,'avcodec_parameters_to_context',C.c_int,C.c_void_p,C.c_void_p)(ctx,params))
    function(codec,'avcodec_parameters_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(params)))
    checked(function(codec,'avcodec_open2',C.c_int,C.c_void_p,C.c_void_p,C.c_void_p)(ctx,encoder,None))
    ptr=function(util,'av_frame_alloc',C.c_void_p)(); frame=C.cast(ptr,C.POINTER(AudioFrame)).contents
    frame.format=function(util,'av_get_sample_fmt',C.c_int,C.c_char_p)(b'fltp');frame.nb_samples=1024;frame.sample_rate=44100
    function(util,'av_channel_layout_default',None,C.POINTER(ChannelLayout),C.c_int)(C.byref(frame.ch_layout),1)
    checked(function(util,'av_frame_get_buffer',C.c_int,C.c_void_p,C.c_int)(ptr,0))
    packet=function(codec,'av_packet_alloc',C.c_void_p)(); prefix=C.cast(packet,C.POINTER(Packet)).contents
    receive=function(codec,'avcodec_receive_packet',C.c_int,C.c_void_p,C.c_void_p)
    send=function(codec,'avcodec_send_frame',C.c_int,C.c_void_p,C.c_void_p)
    result=[]
    def drain():
        while True:
            status=receive(ctx,packet)
            if status in (-35,-11,-541478725): break
            checked(status);result.append(C.string_at(prefix.data,prefix.size));function(codec,'av_packet_unref',None,C.c_void_p)(packet)
    try:
        for start in range(0,count,1024):
            checked(function(util,'av_frame_make_writable',C.c_int,C.c_void_p)(ptr))
            values=(C.c_float*1024).from_address(C.cast(frame.data[0],C.c_void_p).value)
            for i in range(1024): values[i]=mix[start+i] if start+i<count else 0
            frame.pts=start; checked(send(ctx,ptr));drain()
        checked(send(ctx,None));drain();return result
    finally:
        function(codec,'av_packet_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(packet)))
        function(util,'av_frame_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(ptr)))
        function(codec,'avcodec_free_context',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(ctx)))

if __name__ == '__main__':
    try: encode(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],sys.argv[6] if len(sys.argv)>6 else None)
    except Exception as error: print('Software encoder failed: '+str(error),file=sys.stderr); sys.exit(1)
