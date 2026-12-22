#!/usr/bin/env python3
"""Exercise professional JSON rules and local orchestration, not AI quality."""
import contextlib
import copy
import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from run_local_pipeline import STAGES, check_config, run_pipeline
from validate_video import load_json, validate

ROOT=Path(__file__).resolve().parents[1]
PLAN=load_json(ROOT/'assets/example-professional-75s.json')
SCHEMA=load_json(ROOT/'assets/video.schema.json')


class ProfessionalPlanTests(unittest.TestCase):
    def errors(self,change):
        plan=copy.deepcopy(PLAN);change(plan);return validate(plan,SCHEMA)[0]
    def test_examples_are_backward_compatible(self):
        for path in (ROOT/'assets').glob('example*json'):
            self.assertEqual(validate(load_json(path),SCHEMA)[0],[],str(path))
    def test_hook_selection_and_unique_ids(self):
        self.assertTrue(self.errors(lambda p:p['professional_production'].update(selected_hook_id='absent')))
        self.assertTrue(self.errors(lambda p:p['professional_production']['hook_variants'][1].update(hook_id='anti_achat')))
        self.assertTrue(self.errors(lambda p:p['scenes'][0]['voiceover'].update(text='Bonjour et bienvenue.')))
    def test_payoff_and_retention_references(self):
        self.assertTrue(self.errors(lambda p:p['professional_production'].update(payoff_scene_id='scene_01')))
        self.assertTrue(self.errors(lambda p:p['professional_production']['retention_beats'].reverse()))
    def test_local_only_and_quality_floor(self):
        self.assertTrue(self.errors(lambda p:p['professional_production'].update(external_network_allowed=True)))
        self.assertTrue(self.errors(lambda p:p['professional_production'].update(generation_route='connected')))
        self.assertTrue(self.errors(lambda p:p['professional_production'].update(allow_quality_downgrade=True)))
        self.assertTrue(self.errors(lambda p:p['scenes'][0].update(local_visual={'background':'#000000','layers':[]})))
    def test_cta_and_professional_checks(self):
        self.assertTrue(self.errors(lambda p:p['professional_production']['cta'].update(text='Invented CTA')))
        self.assertTrue(self.errors(lambda p:p['production']['checks'].pop()))
        def commercial_none(p):
            p['professional_production']['content_style']='commercial';p['professional_production']['cta']={'action':'none','text':None,'scene_id':None}
        self.assertTrue(self.errors(commercial_none))
    def test_profile_requires_three_hooks_and_natural_voice(self):
        self.assertTrue(self.errors(lambda p:p['professional_production']['hook_variants'].pop()))
        self.assertTrue(self.errors(lambda p:p['professional_production']['voice'].update(source='system_tts')))
    def test_no_claim_of_completed_media(self):
        self.assertEqual(PLAN['production']['stage'],'planned')
        self.assertTrue(all(c['status']=='pending' for c in PLAN['production']['checks']))


class PipelineTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.base=Path(self.temp.name);self.output=self.base/'render'
        self.worker=self.base/'worker.py'
        self.worker.write_text('''import os,sys,json
from pathlib import Path
out=Path(sys.argv[1]);stage=sys.argv[2]
assert os.environ['HF_HUB_OFFLINE']=='1'
assert os.environ['HF_HUB_DISABLE_TELEMETRY']=='1'
if len(sys.argv)>3:
 flag=Path(sys.argv[3])
 if not flag.exists():
  flag.write_text('failed-once');sys.exit(2)
(out/'result.txt').write_text('Synthetic orchestration test only: '+stage)
''')
        dependencies=[[],['voice'],['voice','alignment'],['voice','visuals','alignment'],['assembly']]
        self.config={'schema_version':'1.0','external_network_allowed':False,'stages':[
            {'stage_id':sid,'depends_on':deps,'argv':[sys.executable,str(self.worker),'{output}',sid],
             'required_files':[str(self.worker)],'outputs':['result.txt']} for sid,deps in zip(STAGES,dependencies)]}
    def tearDown(self): self.temp.cleanup()
    def run_it(self,execute=True,plan=None,config=None):
        with contextlib.redirect_stdout(io.StringIO()):
            return run_pipeline(plan or PLAN,config or self.config,self.base,self.output,execute)
    def test_doctor_does_not_create_output(self):
        self.assertTrue(self.run_it(False)['ready_to_run']);self.assertFalse(self.output.exists())
    def test_template_reports_all_missing_commands(self):
        c=load_json(ROOT/'assets/local-pipeline.example.json');r=self.run_it(False,config=c)
        self.assertFalse(r['ready_to_run']);self.assertEqual(len(r['missing']),5);self.assertFalse(self.output.exists())
    def test_execute_checkpoint_and_reuse(self):
        r=self.run_it();self.assertEqual(r['status'],'stages_completed_review_pending')
        before=(self.output/'pipeline-state.json').read_bytes();self.run_it()
        self.assertEqual(before,(self.output/'pipeline-state.json').read_bytes())
        self.assertEqual(len(list((self.output/'stages').glob('*/*/result.txt'))),5)
    def test_failed_attempt_is_preserved_and_resumes(self):
        self.config['stages'][2]['argv'].append(str(self.base/'fail-once'))
        with self.assertRaises(ValueError):self.run_it()
        self.assertTrue((self.output/'stages/visuals/attempt_001/execution.log').is_file())
        self.run_it();state=load_json(self.output/'pipeline-state.json')
        self.assertEqual(len(state['stages']['voice']),1);self.assertEqual(len(state['stages']['visuals']),2)
        self.assertEqual(state['stages']['visuals'][0]['status'],'failed')
    def test_changed_input_requires_new_revision(self):
        self.run_it();p=copy.deepcopy(PLAN);p['title']+=' changed'
        with self.assertRaises(ValueError):self.run_it(plan=p)
    def test_changed_implementation_requires_new_revision(self):
        self.run_it();self.worker.write_text(self.worker.read_text()+'\n# changed\n')
        with self.assertRaises(ValueError):self.run_it()
    def test_changed_completed_output_is_preserved(self):
        self.run_it();p=self.output/'stages/voice/attempt_001/result.txt';p.write_text('user edit')
        with self.assertRaises(ValueError):self.run_it()
        self.assertEqual(p.read_text(),'user edit')
    def test_changed_bundle_is_preserved(self):
        self.run_it();p=self.output/'bundle/narration.txt';p.write_text('user script')
        with self.assertRaises(ValueError):self.run_it()
        self.assertEqual(p.read_text(),'user script')
    def test_all_http_endpoints_rejected(self):
        self.config['stages'][0]['argv']+=['--server','https://example.com/generate']
        with self.assertRaises(ValueError):self.run_it(False)
        self.config['stages'][0]['argv'][-1]='http://127.0.0.1:8188'
        with self.assertRaises(ValueError):self.run_it(False)
    def test_missing_local_file(self):
        self.config['stages'][0]['required_files'].append('missing-model.bin')
        self.assertFalse(self.run_it(False)['ready_to_run'])
        with self.assertRaises(ValueError):self.run_it()
        self.assertFalse(self.output.exists())
    def test_path_escape_and_missing_dependencies_rejected(self):
        self.config['stages'][0]['outputs']=['../escape']
        with self.assertRaises(ValueError):self.run_it(False)
        self.config['stages'][0]['outputs']=['result.txt'];self.config['stages'][3]['depends_on']=['voice']
        with self.assertRaises(ValueError):self.run_it(False)
    def test_empty_output_is_failure(self):
        self.config['stages'][0]['outputs']=['not-emitted.wav']
        with self.assertRaises(ValueError):self.run_it()
        self.assertEqual(load_json(self.output/'pipeline-state.json')['status'],'blocked')
    def test_existing_user_directory_preserved(self):
        self.output.mkdir();marker=self.output/'marker';marker.write_text('user work')
        with self.assertRaises(ValueError):self.run_it()
        self.assertEqual(marker.read_text(),'user work')
    def test_concurrent_or_stale_lock_rejected(self):
        lock=self.base/'render.run-lock';lock.write_text('123')
        with self.assertRaises(ValueError):self.run_it()
        self.assertEqual(lock.read_text(),'123');self.assertFalse(self.output.exists())


if __name__=='__main__': unittest.main()
