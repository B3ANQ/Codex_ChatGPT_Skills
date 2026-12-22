#!/usr/bin/env python3
"""Decode this renderer's MP4 with local FFmpeg 8 libraries; save real decoded PNG previews."""
import ctypes as C
import json
from pathlib import Path
import struct as S
import sys
import zlib
from software_h264 import Frame, AudioFrame, Packet, P, function


def atoms(data, start=0, end=None):
    end = len(data) if end is None else end
    while start < end:
        if start + 8 > end: raise ValueError('Truncated MP4 box.')
        size, kind = S.unpack_from('>I4s', data, start)
        if size < 8 or start + size > end: raise ValueError('Invalid MP4 box length.')
        yield kind, start + 8, start + size
        start += size


def child(data, node, kind):
    return next((a,b) for k,a,b in atoms(data,*node) if k == kind)


def table(data, mdia):
    stbl = child(data,child(data,mdia,b'minf'),b'stbl')
    sz = child(data,stbl,b'stsz')[0]
    fixed,count=S.unpack_from('>II',data,sz+4)
    sizes=[fixed]*count if fixed else list(S.unpack_from('>'+'I'*count,data,sz+12))
    offset=S.unpack_from('>I',data,child(data,stbl,b'stco')[0]+8)[0]
    samples=[]
    for size in sizes: samples.append(data[offset:offset+size]);offset+=size
    return stbl,samples


def png(path, width, height, rgb):
    def chunk(tag, payload): return S.pack('>I',len(payload))+tag+payload+S.pack('>I',zlib.crc32(tag+payload)&0xffffffff)
    rows=b''.join(b'\0'+rgb[y*width*3:(y+1)*width*3] for y in range(height))
    Path(path).write_bytes(b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',S.pack('>IIBBBBB',width,height,8,2,0,0,0))+chunk(b'IDAT',zlib.compress(rows))+chunk(b'IEND',b''))


def verify(path, library_dir, preview_dir):
    root=Path(library_dir); libs={}
    for n in ('avutil','swresample','x264','avcodec','swscale'):
        p=root/('lib'+n+'.dylib')
        if p.exists(): libs[n]=C.CDLL(str(p),mode=C.RTLD_GLOBAL)
    u,c,s=libs['avutil'],libs['avcodec'],libs['swscale']
    if function(u,'avutil_version',C.c_uint)()>>16 != 60 or function(c,'avcodec_version',C.c_uint)()>>16 != 62:
        raise ValueError('Unsupported FFmpeg library ABI.')
    function(u,'av_log_set_level',None,C.c_int)(16)
    data=Path(path).read_bytes();moov=child(data,(0,len(data)),b'moov'); tracks={}
    for k,a,b in atoms(data,*moov):
        if k != b'trak': continue
        mdia=child(data,(a,b),b'mdia');hdlr=child(data,mdia,b'hdlr')[0]
        tracks[data[hdlr+8:hdlr+12]]=mdia
    stbl, samples=table(data,tracks[b'vide'])
    mdhd=child(data,tracks[b'vide'],b'mdhd')[0];fps=S.unpack_from('>I',data,mdhd+12)[0]
    stsd=child(data,stbl,b'stsd'); entry=list(atoms(data,stsd[0]+8,stsd[1]))[0]
    config=child(data,(entry[1]+78,entry[2]),b'avcC');cfg=data[config[0]:config[1]]
    p=6; units=[]
    for _ in range(cfg[5]&31):
        n=S.unpack_from('>H',cfg,p)[0];p+=2;units.append(cfg[p:p+n]);p+=n
    count=cfg[p];p+=1
    for _ in range(count):
        n=S.unpack_from('>H',cfg,p)[0];p+=2;units.append(cfg[p:p+n]);p+=n
    find=function(c,'avcodec_find_decoder_by_name',C.c_void_p,C.c_char_p)
    alloc=function(c,'avcodec_alloc_context3',C.c_void_p,C.c_void_p)
    receive=function(c,'avcodec_receive_frame',C.c_int,C.c_void_p,C.c_void_p)
    send=function(c,'avcodec_send_packet',C.c_int,C.c_void_p,C.c_void_p)
    def check(code):
        if code<0: raise ValueError('Media decode failed: '+str(code))
    def decoder(name):
        codec=find(name);ctx=alloc(codec);check(function(c,'avcodec_open2',C.c_int,C.c_void_p,C.c_void_p,C.c_void_p)(ctx,codec,None));return ctx
    packet=function(c,'av_packet_alloc',C.c_void_p)(); pp=C.cast(packet,C.POINTER(Packet)).contents
    fp=function(u,'av_frame_alloc',C.c_void_p)(); frame=C.cast(fp,C.POINTER(Frame)).contents
    def feed(ctx,payload):
        if payload is None: check(send(ctx,None));return
        check(function(c,'av_new_packet',C.c_int,C.c_void_p,C.c_int)(packet,len(payload)))
        C.memmove(pp.data,payload,len(payload));check(send(ctx,packet));function(c,'av_packet_unref',None,C.c_void_p)(packet)
    ctx=decoder(b'h264'); indices={int(len(samples)*f):i+1 for i,f in enumerate((0.02,0.5,0.97))}; decoded=0;dimensions=None
    def frames():
        nonlocal decoded,dimensions
        while True:
            code=receive(ctx,fp)
            if code in (-35,-11,-541478725): break
            check(code);w,h=frame.width,frame.height;dimensions=(w,h)
            if decoded in indices:
                get=function(s,'sws_getContext',C.c_void_p,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_int,C.c_void_p,C.c_void_p,C.c_void_p)
                rgb_fmt=function(u,'av_get_pix_fmt',C.c_int,C.c_char_p)(b'rgb24')
                scale=get(w,h,frame.format,w,h,rgb_fmt,2,None,None,None)
                out=(C.c_uint8*(w*h*3))();dst=(P*8)();dst[0]=C.cast(out,P);stride=(C.c_int*8)();stride[0]=w*3
                check(function(s,'sws_scale',C.c_int,C.c_void_p,C.POINTER(P),C.POINTER(C.c_int),C.c_int,C.c_int,C.POINTER(P),C.POINTER(C.c_int))(scale,frame.data,frame.linesize,0,h,dst,stride))
                png(Path(preview_dir)/('preview_'+str(indices[decoded])+'.png'),w,h,bytes(out))
                function(s,'sws_freeContext',None,C.c_void_p)(scale)
            decoded+=1
    for i,sample in enumerate(samples):
        payload=b''.join(b'\0\0\0\1'+unit for unit in units) if i==0 else b''
        pos=0
        while pos<len(sample):
            n=S.unpack_from('>I',sample,pos)[0];pos+=4;payload+=b'\0\0\0\1'+sample[pos:pos+n];pos+=n
        feed(ctx,payload);frames()
    feed(ctx,None);frames()
    if decoded != len(samples): raise ValueError('Decoded frame count differs from MP4 sample count.')
    function(c,'avcodec_free_context',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(ctx)))
    peak=0.0;audio_samples=0
    if b'soun' in tracks:
        _, audio=table(data,tracks[b'soun']);ctx=decoder(b'aac'); af=C.cast(fp,C.POINTER(AudioFrame)).contents
        for sample in audio:
            n=len(sample)+7;header=bytes([255,241,0x50,0x40|((n>>11)&3),(n>>3)&255,((n&7)<<5)|31,252])
            feed(ctx,header+sample)
            while True:
                code=receive(ctx,fp)
                if code in (-35,-11,-541478725): break
                check(code)
                if af.format != function(u,'av_get_sample_fmt',C.c_int,C.c_char_p)(b'fltp'): raise ValueError('Unexpected decoded AAC sample format.')
                values=C.cast(af.data[0],C.POINTER(C.c_float))
                for i in range(af.nb_samples): peak=max(peak,abs(values[i]))
                audio_samples+=af.nb_samples
        function(c,'avcodec_free_context',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(ctx)))
    function(u,'av_frame_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(fp)))
    function(c,'av_packet_free',None,C.POINTER(C.c_void_p))(C.byref(C.c_void_p(packet)))
    return {'decoded_video_frames':decoded,'fps':fps,'width':dimensions[0],'height':dimensions[1], 'duration_seconds':decoded/fps,'decoded_audio_samples':audio_samples,'audio_peak':peak,'video_codec':'h264','audio_codec':'aac' if b'soun' in tracks else None}

if __name__=='__main__':
    try: print(json.dumps(verify(sys.argv[1],sys.argv[2],sys.argv[3]),indent=2))
    except Exception as e: print('Verification failed: '+str(e),file=sys.stderr);sys.exit(1)
