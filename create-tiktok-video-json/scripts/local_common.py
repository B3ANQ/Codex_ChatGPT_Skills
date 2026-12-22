"""Shared local-only utilities; no network client or desktop application API."""
import array
import hashlib
import importlib.util
import json
import math
import os
from pathlib import Path
import shutil
import socket
import subprocess
import sys
import wave

HERE=Path(__file__).resolve().parent
ROOT=HERE.parent
DEFAULT_RUNTIME=ROOT/'.runtime'
LANGUAGES={'fr':('fr-fr','ff_siwis'),'en':('en-us','af_heart'),'es':('es','ef_dora'),
           'it':('it','if_sara'),'pt':('pt-br','pf_dora')}


def offline():
    """Block Python IP sockets, including loopback, before importing ML libraries.
    Third-party/native child processes still need their own offline settings.
    """
    os.environ.update(HF_HUB_OFFLINE='1',TRANSFORMERS_OFFLINE='1',HF_DATASETS_OFFLINE='1',
        HF_HUB_DISABLE_TELEMETRY='1',DO_NOT_TRACK='1',TOKENIZERS_PARALLELISM='false')
    original=socket.socket
    if getattr(original,'creator_offline',False): return
    class OfflineSocket(original):
        creator_offline=True
        def connect(self,address):
            if self.family in (socket.AF_INET,socket.AF_INET6):
                raise OSError('Network disabled during local video production.')
            return super().connect(address)
        def connect_ex(self,address):
            if self.family in (socket.AF_INET,socket.AF_INET6):
                raise OSError('Network disabled during local video production.')
            return super().connect_ex(address)
    socket.socket=OfflineSocket
    def no_connection(*args,**kwargs): raise OSError('Network disabled during local video production.')
    socket.create_connection=no_connection
    socket.getaddrinfo=no_connection


def sha256(path):
    h=hashlib.sha256()
    with Path(path).open('rb') as f:
        for block in iter(lambda:f.read(1024*1024),b''): h.update(block)
    return h.hexdigest()


def write_json(path,value):
    Path(path).write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False)+'\n')


def local_file(location,base):
    if not isinstance(location,str) or not location or '://' in location:
        raise ValueError('An existing local media/model path is required; URLs are forbidden.')
    path=Path(location).expanduser();path=path if path.is_absolute() else base/path
    if not path.is_file(): raise ValueError('Local file missing: '+str(path))
    return path.resolve()


def fresh_output(path,allow_log=False):
    path=Path(path).resolve()
    if path.exists() and any(not (allow_log and p.name=='execution.log' and p.is_file()) for p in path.iterdir()): raise ValueError('Output is not empty; existing files are preserved: '+str(path))
    path.mkdir(parents=True,exist_ok=True)
    return path


def ffmpeg_exe():
    explicit=os.environ.get('CREATOR_FFMPEG')
    if explicit:
        if not Path(explicit).is_file(): raise ValueError('CREATOR_FFMPEG is not a local executable.')
        os.environ['IMAGEIO_FFMPEG_EXE']=explicit
        return explicit
    found=shutil.which('ffmpeg')
    if found:return found
    try:
        import imageio_ffmpeg
        return imageio_ffmpeg.get_ffmpeg_exe()
    except ImportError as e:
        raise ValueError('Install the local core requirements or provide a local ffmpeg executable.') from e


def execute(argv):
    p=subprocess.run([str(x) for x in argv],capture_output=True,text=True)
    if p.returncode: raise ValueError('Local media command failed:\n'+p.stderr[-3000:])
    return p


def media_info(path):
    """Probe with the local FFmpeg binary shipped by imageio-ffmpeg; no ffprobe."""
    import imageio_ffmpeg
    path=local_file(str(path),Path.cwd())
    reader=imageio_ffmpeg.read_frames(str(path),input_params=['-protocol_whitelist','file,pipe'])
    try:return next(reader)
    finally:reader.close()


def write_pcm(path,samples,rate):
    values=array.array('h')
    peak=0.0
    for sample in samples:
        v=float(sample)
        if not math.isfinite(v):raise ValueError('Voice model returned non-finite samples.')
        peak=max(peak,abs(v));values.append(round(max(-1,min(1,v))*32767))
    if not values or peak<=1e-7:raise ValueError('Voice model returned empty/silent audio.')
    if peak>1:raise ValueError('Voice model output clips; fix the source instead of hiding clipping.')
    if sys.byteorder!='little': values.byteswap()
    with wave.open(str(path),'wb') as f:
        f.setnchannels(1);f.setsampwidth(2);f.setframerate(rate);f.writeframes(values.tobytes())
    return len(values),peak


def fit_scene_frames(original,speech_samples,rate,fps=30):
    if len(original)!=len(speech_samples):raise ValueError('Scene/audio counts differ.')
    lengths=[max(n,math.ceil(count*fps/rate)+4) for n,count in zip(original,speech_samples)]
    if sum(lengths)>90*fps:
        raise ValueError('Natural narration exceeds 90 seconds after scene allocation. Shorten the script; speech is never cut or unnaturally accelerated.')
    if sum(lengths)<60*fps:raise ValueError('Result is shorter than 60 seconds.')
    return lengths
