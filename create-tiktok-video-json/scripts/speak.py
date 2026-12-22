#!/usr/bin/env python3
"""Audition a free installed neural voice locally, without a video or server."""
import argparse,json,math,sys
from pathlib import Path
from local_video import DEFAULT,LANG,file_path,offline,pcm,save,sha

def main():
 p=argparse.ArgumentParser(description=__doc__);p.add_argument('--runtime',type=Path,default=DEFAULT)
 p.add_argument('--list-voices',action='store_true');p.add_argument('--text');p.add_argument('--text-file',type=Path)
 p.add_argument('--language',default='fr-fr');p.add_argument('--voice');p.add_argument('--speed',type=float,default=1.0);p.add_argument('--output-dir',type=Path)
 a=p.parse_args()
 try:
  offline();root=a.runtime.resolve()/'models/kokoro';model=file_path(str(root/'kokoro-v1.0.onnx'),Path.cwd());voices=file_path(str(root/'voices-v1.0.bin'),Path.cwd())
  import numpy as np
  with np.load(str(voices),allow_pickle=False) as inventory:names=sorted(inventory.files)
  if a.list_voices:print(json.dumps({'voices':names,'source':str(voices)},indent=2));return 0
  if bool(a.text)==bool(a.text_file):raise ValueError('Provide exactly one of --text or --text-file.')
  text=a.text if a.text is not None else a.text_file.read_text()
  if not text.strip():raise ValueError('Speech text is empty.')
  if not a.output_dir:raise ValueError('--output-dir is required for speech output.')
  if a.output_dir.exists():raise ValueError('Output exists; preserve the prior audition and choose a new directory.')
  language=a.language.lower();short=language.split('-')[0]
  if short not in LANG:raise ValueError('Unsupported language mapping.')
  lang,default=LANG[short]
  if language=='en-gb':lang,default='en-gb','bf_isabella'
  selected=a.voice or default
  if selected not in names:raise ValueError('Voice does not exist in this local bundle.')
  if not math.isfinite(a.speed) or not .9<=a.speed<=1.1:raise ValueError('Use speed 0.9–1.1.')
  from kokoro_onnx import Kokoro
  engine=Kokoro(str(model),str(voices));audio,rate=engine.create(text,voice=selected,speed=a.speed,lang=lang)
  a.output_dir.mkdir(parents=True)
  n,peak=pcm(a.output_dir/'voice.wav',audio,rate)
  receipt={'model':'Kokoro v1.0 ONNX','model_sha256':sha(model),'voice':selected,'language':lang,'sample_rate':rate,'duration_seconds':n/rate,'peak':peak,'voice_source':'local_neural_tts','human_actor':False,'naturalness':'pending listening review','file':str((a.output_dir/'voice.wav').resolve())}
  save(a.output_dir/'receipt.json',receipt);print(json.dumps(receipt,ensure_ascii=False,indent=2));return 0
 except (OSError,ValueError,KeyError,ImportError,RuntimeError) as e:print('Local speech blocked: '+str(e),file=sys.stderr);return 1
if __name__=='__main__':sys.exit(main())
