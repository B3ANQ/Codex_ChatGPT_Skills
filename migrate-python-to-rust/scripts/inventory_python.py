#!/usr/bin/env python3
"""Read-only Python/Rust inventory. Never imports or executes the inspected project."""
import argparse
import ast
import json
import os
from pathlib import Path
import platform
import sys
import tokenize

EXCLUDED={'.git','.venv','venv','__pycache__','.tox','.nox','.mypy_cache','.pytest_cache',
          '.ruff_cache','.runtime','node_modules','target','dist','build'}
CONFIGS={'pyproject.toml','setup.py','setup.cfg','Pipfile','Pipfile.lock','poetry.lock','uv.lock',
         'pdm.lock','environment.yml','environment.yaml','Cargo.toml','Cargo.lock',
         'compose.yml','compose.yaml','docker-compose.yml','docker-compose.yaml'}
SIGNALS={
    'web_imports':{'fastapi','flask','django','starlette','aiohttp','tornado','sanic'},
    'worker_queue_imports':{'celery','rq','dramatiq','arq','kafka','pika'},
    'storage_client_imports':{'sqlalchemy','psycopg','psycopg2','asyncpg','sqlite3','redis','pymongo','boto3'},
    'native_data_or_ml_imports':{'numpy','pandas','polars','pyarrow','torch','tensorflow','onnxruntime','scipy'},
    'concurrency_imports':{'asyncio','threading','multiprocessing','concurrent'},
}


def main_guard(node):
    return (isinstance(node,ast.If) and isinstance(node.test,ast.Compare) and
            isinstance(node.test.left,ast.Name) and node.test.left.id=='__name__' and
            len(node.test.ops)==1 and isinstance(node.test.ops[0],ast.Eq) and
            len(node.test.comparators)==1 and isinstance(node.test.comparators[0],ast.Constant) and
            node.test.comparators[0].value=='__main__')


def inventory(project,max_files=2000,max_file_bytes=1048576,exclude=(),include_dirs=()):
    root=Path(project).expanduser().resolve()
    if not root.is_dir():raise ValueError('Project must be an existing directory.')
    if max_files<1 or max_file_bytes<1:raise ValueError('Inventory limits must be positive.')
    omitted=(EXCLUDED|set(exclude))-set(include_dirs)
    files=[];skipped=[];configs=[];import_roots=set();considered=0;limit_reached=False
    def walk_error(error):
        path=Path(error.filename) if error.filename else root
        try:name=path.relative_to(root).as_posix()
        except ValueError:name='.'
        skipped.append({'path':name,'reason':'directory_unreadable','error_type':type(error).__name__})
    for parent,dirs,names in os.walk(root,followlinks=False,onerror=walk_error):
        parent=Path(parent)
        kept=[]
        for name in sorted(dirs):
            child=parent/name
            if child.is_symlink():skipped.append({'path':child.relative_to(root).as_posix(),'reason':'symlink_directory'})
            elif name not in omitted:kept.append(name)
        dirs[:]=kept
        for name in sorted(names):
            path=parent/name;relative=path.relative_to(root).as_posix()
            is_python=path.suffix=='.py'
            is_config=(name in CONFIGS or name.startswith('requirements') and name.endswith('.txt') or name.startswith('Dockerfile'))
            if not (is_python or is_config):continue
            if path.is_symlink():
                skipped.append({'path':relative,'reason':'symlink_file'});continue
            if is_config:configs.append(relative)
            if not is_python:continue
            if considered>=max_files:
                limit_reached=True;break
            considered+=1
            try:
                size=path.stat().st_size
                if size>max_file_bytes:
                    skipped.append({'path':relative,'reason':'file_size_limit','bytes':size});continue
                with tokenize.open(path) as stream:source=stream.read()
                tree=ast.parse(source,filename=relative)
            except (OSError,UnicodeError,SyntaxError,RecursionError) as error:
                # Avoid exception messages/source lines, which can contain source literals/secrets.
                skipped.append({'path':relative,'reason':'unparsed','error_type':type(error).__name__,
                                'line':getattr(error,'lineno',None)});continue
            imports=set();functions=async_functions=classes=0
            for node in ast.walk(tree):
                if isinstance(node,ast.Import):imports.update(alias.name for alias in node.names)
                elif isinstance(node,ast.ImportFrom):imports.add('.'*node.level+(node.module or ''))
                elif isinstance(node,ast.FunctionDef):functions+=1
                elif isinstance(node,ast.AsyncFunctionDef):async_functions+=1
                elif isinstance(node,ast.ClassDef):classes+=1
            import_roots.update(name.split('.')[0] for name in imports if name and not name.startswith('.'))
            files.append({'path':relative,'bytes':size,'lines':len(source.splitlines()),'imports':sorted(imports),
                          'functions':functions,'async_functions':async_functions,'classes':classes,
                          'main_guard':any(main_guard(node) for node in tree.body)})
        if limit_reached:break
    return {'schema_version':'1.0','root':str(root),'python_parser':platform.python_version(),
            'python_files_considered':considered,'python_files_parsed':len(files),'truncated':limit_reached,
            'excluded_directory_names':sorted(omitted),'max_files':max_files,'max_file_bytes':max_file_bytes,
            'configuration_paths':configs,'rust_manifest_paths':[p for p in configs if Path(p).name=='Cargo.toml'],
            'import_signals':{key:sorted(import_roots&values) for key,values in SIGNALS.items()},
            'files':files,'skipped':skipped,'performance_evidence':'not_collected',
            'limitations':['Static AST/import inventory only; no project module was imported or executed.',
                          'Imports are hints, not a complete dependency graph or evidence of installed packages.',
                          'No bottleneck, memory consumption, Rust suitability or speedup is established.',
                          'Excluded, oversized, unparsed and symlinked content is outside coverage; dynamic imports may be missed.',
                          'Use the project-compatible Python parser when its syntax is newer than this interpreter.']}


def main():
    parser=argparse.ArgumentParser(description=__doc__);parser.add_argument('project',type=Path)
    parser.add_argument('--max-files',type=int,default=2000);parser.add_argument('--max-file-bytes',type=int,default=1048576)
    parser.add_argument('--exclude-dir',action='append',default=[]);parser.add_argument('--include-dir',action='append',default=[])
    args=parser.parse_args()
    try:
        print(json.dumps(inventory(args.project,args.max_files,args.max_file_bytes,args.exclude_dir,args.include_dir),ensure_ascii=False,indent=2));return 0
    except (OSError,ValueError) as error:
        print(json.dumps({'status':'blocked','error_type':type(error).__name__,'reason':str(error)},ensure_ascii=False));return 1


if __name__=='__main__':raise SystemExit(main())
