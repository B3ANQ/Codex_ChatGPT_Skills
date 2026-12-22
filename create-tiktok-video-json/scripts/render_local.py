#!/usr/bin/env python3
import argparse,json,math,os,sys
from pathlib import Path
from local_video import DEFAULT,load_json,offline,readiness,run

def main():
    p=argparse.ArgumentParser(description='Offline voice/editing with direct models or ready Blender MCP footage. MCP authoring runs separately.')
    p.add_argument('plan',type=Path);p.add_argument('--runtime',type=Path,default=DEFAULT);p.add_argument('--run',action='store_true')
    p.add_argument('--output-dir',type=Path);p.add_argument('--footage-only',action='store_true')
    p.add_argument('--device',choices=('auto','cuda','mps','cpu'),default='auto');p.add_argument('--allow-cpu-video',action='store_true');p.add_argument('--speed',type=float,default=1.0)
    a=p.parse_args();lock=None
    try:
        if not math.isfinite(a.speed) or not .9<=a.speed<=1.1:raise ValueError('Use natural speech speed 0.9–1.1; rewrite overlong narration.')
        plan=load_json(a.plan);offline();root=a.runtime.resolve();base=a.plan.resolve().parent
        if not a.run:result=readiness(plan,root,base,a.footage_only)
        else:
            out=(a.output_dir or Path('TikTok_Videos')/plan['video_id']/('v'+str(plan['revision']).zfill(3))/'production').resolve();out.parent.mkdir(parents=True,exist_ok=True)
            lock=out.parent/(out.name+'.run-lock')
            try:fd=os.open(lock,os.O_CREAT|os.O_EXCL|os.O_WRONLY,0o600)
            except FileExistsError:lock=None;raise ValueError('Run lock exists; inspect active/interrupted work before resuming.')
            with os.fdopen(fd,'w') as f:f.write(str(os.getpid()))
            result=run(plan,root,base,out,a.footage_only,a.device,a.allow_cpu_video,a.speed)
        print(json.dumps(result,ensure_ascii=False,indent=2));return 0 if result.get('ready_to_run',True) else 1
    except (OSError,ValueError,KeyError,ImportError,RuntimeError) as e:print('Local production blocked: '+str(e),file=sys.stderr);return 1
    finally:
        if lock is not None:lock.unlink()
if __name__=='__main__':sys.exit(main())
