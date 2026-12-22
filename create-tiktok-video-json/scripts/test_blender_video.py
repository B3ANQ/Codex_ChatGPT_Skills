"""Blender route contracts and file bridge; synthetic fixtures are not Blender renders."""
import copy
import importlib.util
import json
from pathlib import Path
import tempfile
import unittest
import wave
from blender_video import prepare, register
from local_video import DEFAULT, cmd, ffmpeg, info, readiness, run, validate, visuals
from validate_video import load_json

ROOT=Path(__file__).resolve().parents[1]
PLAN=load_json(ROOT/'assets/example-blender-75s.json')
MEDIA_AVAILABLE=bool(importlib.util.find_spec('imageio_ffmpeg'))


class BlenderContractTests(unittest.TestCase):
    def errors(self,change):
        plan=copy.deepcopy(PLAN);change(plan);return validate(plan)[0]

    def test_examples_stay_compatible(self):
        for path in (ROOT/'assets').glob('example*.json'):
            self.assertEqual(validate(load_json(path))[0],[],str(path))

    def test_route_requires_explicit_shot_contract(self):
        self.assertTrue(self.errors(lambda p:p.pop('blender_production')))
        self.assertTrue(self.errors(lambda p:p['professional_production'].update(generation_route='local')))
        self.assertTrue(self.errors(lambda p:p['blender_production']['shots'][0].update(frame_end=149)))
        self.assertTrue(self.errors(lambda p:p['blender_production']['shots'][0].update(scene_id='absent')))
        self.assertTrue(self.errors(lambda p:p['blender_production']['shots'].append(p['blender_production']['shots'][0])))
        self.assertTrue(self.errors(lambda p:p['blender_production']['shots'][0].pop('camera')))

    def test_missing_blender_shots_never_fall_back_to_neural_generation(self):
        report=readiness(PLAN,DEFAULT,ROOT/'assets')
        self.assertFalse(report['ready_to_run'])
        self.assertTrue(any('Blender MCP' in e for e in report['missing']))
        self.assertFalse(any('Wan' in e or 'SD1.5' in e for e in report['missing']))
        with tempfile.TemporaryDirectory() as tmp:
            with self.assertRaisesRegex(ValueError,'Missing ready local footage'):
                visuals(PLAN,Path(tmp),DEFAULT,ROOT/'assets')
            self.assertEqual(list(Path(tmp).iterdir()),[])

    def test_vector_layers_and_unverified_blender_completion_rejected(self):
        self.assertTrue(self.errors(lambda p:p['scenes'][0].update(local_visual={'background':'#ffffff','layers':[]})))
        self.assertTrue(self.errors(lambda p:p['production']['checks'].pop()))
        self.assertTrue(self.errors(lambda p:p['production'].update(stage='verified',rendered_file='fake.mp4',actual_duration_frames=2250)))

    def test_pdf_planner_keeps_blender_shots_and_source_citations(self):
        from pdf_to_videos import make_plan
        hooks=[{'spoken_line':'Une forme change.','opening_visual':'A geometric object moves.','why_relevant':'Visible change.'},
               {'spoken_line':'Regarde cet espace.','opening_visual':'A desk transforms.','why_relevant':'Concrete scene.'},
               {'spoken_line':'Et si on construisait ?','opening_visual':'Blocks assemble.','why_relevant':'Clear promise.'}]
        creative={'hooks':hooks,'selected_hook':0,'scenes':[
            {'beat':beat,'narration':'Une forme change.' if i==0 else 'Une étape illustrative.',
             'visual_prompt':'Animate original blocks.','claim_ids':['claim_01']}
            for i,beat in enumerate(['hook','development','development','payoff'])]}
        facts=[{'claim_id':'claim_01','page':1,'quote':'Un fait.','claim':'Un fait.','topic':'Forme'}]
        document={'path':'source.pdf','sha256':'a'*64,'page_count':1}
        plan=make_plan(creative,{'title':'Transformation'},facts,document,1,'cartoon_3d','blender_mcp',75,'fr-FR','Original blocks.')
        self.assertEqual(validate(plan)[0],[])
        self.assertEqual(plan['source_document']['citations'],facts)
        self.assertEqual(len(plan['blender_production']['shots']),4)
        self.assertTrue(all(a['kind']=='video' and a['status']=='planned' for a in plan['assets']))


@unittest.skipUnless(MEDIA_AVAILABLE,'Use the core runtime with imageio-ffmpeg for media bridge tests.')
class BlenderMediaTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.plan=copy.deepcopy(PLAN)
        self.audio=self.root/'test-signal.wav'
        self.write_audio(self.audio,.2)
        self.plan['assets'].append({'asset_id':'test_voice','kind':'audio','source':'user_supplied','status':'ready',
            'rights_status':'needs_clearance','generation_prompt':'Synthetic test signal only; not a narration performance.',
            'negative_prompt':'','location':str(self.audio),'duration_frames':6,'reference_ids':[]})
        for scene in self.plan['scenes']:
            scene['voiceover'].update(audio_asset_id='test_voice',estimated_duration_frames=6)
        self.path=self.root/'plan.json';self.path.write_text(json.dumps(self.plan))
        self.blend=self.root/'test-source.blend';self.blend.write_bytes(b'SYNTHETIC TEST FIXTURE, NOT A BLENDER SCENE')

    def tearDown(self):self.tmp.cleanup()

    def write_audio(self,path,seconds):
        with wave.open(str(path),'wb') as stream:
            stream.setnchannels(1);stream.setsampwidth(2);stream.setframerate(24000)
            stream.writeframes(b'\x01\x00'*round(seconds*24000))

    def clip(self,frames=150):
        path=self.root/('synthetic-'+str(frames)+'.mp4')
        cmd([ffmpeg(),'-nostdin','-v','error','-n','-f','lavfi','-i','color=c=gray:s=1080x1920:r=30',
             '-frames:v',str(frames),'-c:v','libx264','-preset','ultrafast','-pix_fmt','yuv420p',path])
        return path

    def prepared(self):
        out=self.root/'prepared';prepare(self.path,out,self.root/'unused-runtime')
        return out/'alignment/aligned-video.json'

    def test_prepare_measures_audio_and_reuses_intact_outputs(self):
        path=self.prepared();aligned=load_json(path)
        self.assertEqual(validate(aligned)[0],[])
        self.assertTrue(all(s['voiceover']['timing_status']=='aligned' for s in aligned['scenes']))
        self.assertEqual(aligned['production']['stage'],'planned')
        self.assertTrue(prepare(self.path,path.parent.parent,self.root/'unused-runtime')['reused'])
        jobs=load_json(path.parent.parent/'blender-shots.json')
        self.assertEqual(jobs['status'],'planned_for_mcp_authoring')
        self.assertFalse(list(self.root.rglob('*.mp4')))
        path.write_text('USER EDIT')
        with self.assertRaisesRegex(ValueError,'changed'):prepare(self.path,path.parent.parent,self.root/'unused-runtime')
        self.assertEqual(path.read_text(),'USER EDIT')

    def test_voice_expansion_updates_pending_blender_frame_ranges(self):
        longer=self.root/'longer.wav';self.write_audio(longer,6)
        # Deliberately stale source duration metadata: preparation must measure the actual audio.
        extra=copy.deepcopy(self.plan['assets'][-1]);extra.update(asset_id='longer_voice',location=str(longer),duration_frames=6)
        self.plan['assets'].append(extra);self.plan['scenes'][0]['voiceover']['audio_asset_id']='longer_voice'
        self.path.write_text(json.dumps(self.plan))
        aligned=load_json(self.prepared())
        self.assertEqual(aligned['blender_production']['shots'][0]['frame_end'],184)
        self.assertEqual(validate(aligned)[0],[])

    def test_register_decoded_clips_without_claiming_mcp_or_final_render(self):
        prepared=self.prepared();clip=self.clip()
        mapping=self.root/'clips.json';mapping.write_text(json.dumps({s['scene_id']:clip.name for s in self.plan['scenes']}))
        out=self.root/'registered';result=register(prepared,mapping,self.blend,out)
        self.assertFalse(result['mcp_invocation_independently_verified'])
        ready=load_json(out/'video.json')
        self.assertEqual(validate(ready)[0],[])
        self.assertEqual(ready['production']['stage'],'planned')
        self.assertIsNone(ready['production']['rendered_file'])
        self.assertTrue(all(c['status']=='pending' for c in ready['production']['checks']))
        self.assertTrue(all(a['status']=='ready' for a in ready['assets']))
        self.assertTrue(register(prepared,mapping,self.blend,out)['reused'])
        mapping.write_text('{}')
        with self.assertRaisesRegex(ValueError,'exactly'):register(prepared,mapping,self.blend,self.root/'missing')
        self.assertFalse((self.root/'missing').exists())

    def test_short_clip_and_existing_user_output_preserved(self):
        prepared=self.prepared();clip=self.clip(149)
        mapping=self.root/'clips.json';mapping.write_text(json.dumps({s['scene_id']:clip.name for s in self.plan['scenes']}))
        with self.assertRaisesRegex(ValueError,'decoded frames'):register(prepared,mapping,self.blend,self.root/'bad')
        self.assertFalse((self.root/'bad').exists())
        out=self.root/'user';out.mkdir();(out/'note').write_text('keep')
        with self.assertRaisesRegex(ValueError,'preserved'):prepare(self.path,out,self.root/'unused-runtime')
        self.assertEqual((out/'note').read_text(),'keep')

    def test_registered_synthetic_footage_assembles_to_real_mp4(self):
        # This verifies the media handoff only, not Blender execution or narration quality.
        for scene in self.plan['scenes']:
            scene['voiceover']['text']='Une forme change.'
            for cue in scene['captions']:cue['text']='Une forme change.'
        profile=self.plan['professional_production']
        profile['hook_variants'][0]['spoken_line']='Une forme change.'
        profile['cta']['text']='Une forme change.'
        self.path.write_text(json.dumps(self.plan))
        prepared=self.prepared();clip=self.clip()
        mapping=self.root/'clips.json';mapping.write_text(json.dumps({s['scene_id']:clip.name for s in self.plan['scenes']}))
        registered=self.root/'registered';register(prepared,mapping,self.blend,registered)
        ready=load_json(registered/'video.json')
        result=run(ready,self.root/'unused-runtime',registered,self.root/'production')
        output=Path(result['video'])
        self.assertTrue(output.is_file());self.assertEqual(result['status'],'rendered_review_pending')
        meta=info(output)
        self.assertEqual(tuple(meta['size']),(1080,1920));self.assertEqual(round(meta['duration']*30),2250)


if __name__=='__main__':unittest.main()
