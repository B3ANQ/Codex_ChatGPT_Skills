#!/usr/bin/env python3
"""Check local file availability without opening cloud-evicted content.

Run with the system Python before importing the ML runtime. In particular,
is_file() alone cannot distinguish a macOS dataless placeholder from local bytes.
"""
import argparse
import json
import os
from pathlib import Path
import sys

MAC_DATALESS = 0x40000000


def unavailable(paths, limit=30):
    result=[]
    for root in paths:
        root=Path(root).expanduser().absolute()
        if not root.exists():
            result.append({'path':str(root),'reason':'missing'})
            continue
        def inspect(path):
            try:
                metadata=path.stat()
                if getattr(metadata,'st_flags',0)&MAC_DATALESS:
                    result.append({'path':str(path),'reason':'macOS cloud-only/dataless placeholder'})
            except OSError as error:result.append({'path':str(path),'reason':str(error)})
        if root.is_file():inspect(root)
        else:
            for parent,dirs,names in os.walk(root):
                dirs[:]=[d for d in dirs if d not in ('.git','__pycache__')]
                for name in names:
                    inspect(Path(parent)/name)
                    if len(result)>=limit:return result
    return result


def require_local(*paths):
    missing=unavailable(paths)
    if missing:
        raise ValueError('Files are not available locally: '+missing[0]['path']+
                         '. In Finder choose Keep Downloaded/Download Now, or use a fully local cache outside synchronized storage. No model inference was tested.')


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('paths',nargs='+',type=Path)
    args=parser.parse_args()
    missing=unavailable(args.paths)
    print(json.dumps({'all_files_local':not missing,'unavailable_sample':missing,
        'sample_limit':30,'inference_tested':False},indent=2))
    return 1 if missing else 0


if __name__=='__main__':sys.exit(main())
