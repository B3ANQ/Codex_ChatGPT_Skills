"""Verify static coverage and honest limits without importing inspected code."""
import json
from pathlib import Path
import tempfile
import unittest
from inventory_python import inventory


class InventoryTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)

    def tearDown(self):self.tmp.cleanup()

    def test_inventory_never_executes_code_and_reports_import_hints(self):
        marker=self.root/'executed'
        source=self.root/'app.py'
        source.write_text('from pathlib import Path\nPath('+repr(str(marker))+').write_text("no")\n'
            'import fastapi, numpy\nfrom .internal import run\n'
            'async def serve():\n    pass\n'
            'def calculate():\n    pass\n'
            'class Worker:\n    pass\n'
            'if __name__ == "__main__":\n    serve()\n')
        (self.root/'pyproject.toml').write_text('[project]\nname="sample"\n')
        result=inventory(self.root)
        self.assertFalse(marker.exists());self.assertEqual(result['python_files_parsed'],1)
        row=result['files'][0]
        self.assertEqual(row['functions'],1);self.assertEqual(row['async_functions'],1)
        self.assertEqual(row['classes'],1);self.assertTrue(row['main_guard'])
        self.assertIn('.internal',row['imports'])
        self.assertEqual(result['import_signals']['web_imports'],['fastapi'])
        self.assertEqual(result['import_signals']['native_data_or_ml_imports'],['numpy'])
        self.assertEqual(result['performance_evidence'],'not_collected')
        self.assertIn('pyproject.toml',result['configuration_paths'])

    def test_excluded_directories_and_rust_workspace_are_preserved(self):
        for name in ['.venv','target','src']:
            (self.root/name).mkdir();(self.root/name/'module.py').write_text('pass\n')
        (self.root/'Cargo.toml').write_text('[workspace]\nmembers=[]\n')
        result=inventory(self.root)
        self.assertEqual([r['path'] for r in result['files']],['src/module.py'])
        self.assertEqual(result['rust_manifest_paths'],['Cargo.toml'])
        included=inventory(self.root,include_dirs=['target'])
        self.assertEqual(len(included['files']),2)
        self.assertTrue((self.root/'.venv/module.py').is_file())

    def test_parse_errors_do_not_leak_source_literals_or_hide_other_files(self):
        (self.root/'bad.py').write_text('secret="NEVER_PRINT_THIS"\ndef broken(:\n')
        (self.root/'valid.py').write_text('import asyncio\n')
        result=inventory(self.root)
        self.assertEqual(result['python_files_parsed'],1)
        self.assertEqual(result['skipped'][0]['reason'],'unparsed')
        self.assertNotIn('NEVER_PRINT_THIS',json.dumps(result))
        self.assertEqual(result['import_signals']['concurrency_imports'],['asyncio'])

    def test_symlinks_are_not_followed(self):
        outside=self.root/'outside';outside.mkdir();(outside/'secret.py').write_text('pass\n')
        project=self.root/'project';project.mkdir()
        (project/'linked').symlink_to(outside,target_is_directory=True)
        (project/'file.py').symlink_to(outside/'secret.py')
        result=inventory(project)
        self.assertEqual(result['files'],[])
        self.assertEqual({r['reason'] for r in result['skipped']},{'symlink_directory','symlink_file'})

    def test_limits_are_explicit_and_scan_is_repeatable(self):
        for name in ['a.py','b.py','c.py']:(self.root/name).write_text('pass\n')
        first=inventory(self.root,max_files=1)
        self.assertTrue(first['truncated']);self.assertEqual(first['python_files_parsed'],1)
        self.assertEqual(first,inventory(self.root,max_files=1))
        limited=inventory(self.root,max_file_bytes=1)
        self.assertEqual(limited['python_files_parsed'],0)
        self.assertTrue(all(r['reason']=='file_size_limit' for r in limited['skipped']))

    def test_empty_invalid_and_encoded_projects(self):
        self.assertEqual(inventory(self.root)['files'],[])
        with self.assertRaises(ValueError):inventory(self.root/'missing')
        with self.assertRaises(ValueError):inventory(self.root,max_files=0)
        (self.root/'legacy.py').write_bytes(b'# coding: latin-1\nlabel="caf\xe9"\n')
        result=inventory(self.root);self.assertEqual(result['python_files_parsed'],1)
        self.assertEqual(result['skipped'],[])


if __name__=='__main__':unittest.main()
