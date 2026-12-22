"""Exercise the real bundled JS engine and preservation of generated scripts."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import unittest
from build import build

ARCHIVE=Path(os.environ.get('GRAMMALECTE_XPI','/nonexistent'))


@unittest.skipUnless(ARCHIVE.is_file(),'Provide the pinned local package in GRAMMALECTE_XPI.')
class LocalHelperTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.output=self.root/'helper';build(self.output,ARCHIVE,'#sentence')
    def tearDown(self):self.tmp.cleanup()
    def invoke(self,phrases):
        code='''const fs=require('fs'),vm=require('vm');let calls=0;
        const forbidden=()=>{calls++;throw Error('Network attempt');};
        const engine=vm.runInNewContext(fs.readFileSync(process.argv[1],'utf8'),{console,fetch:forbidden,XMLHttpRequest:forbidden,WebSocket:forbidden},{timeout:20000});
        const rows=JSON.parse(process.argv[2]).map(text=>engine(text));
        console.log(JSON.stringify({rows,calls}));'''
        p=subprocess.run(['node','-e',code,str(self.output/'engine.js'),json.dumps(phrases)],capture_output=True,text=True,check=True)
        return json.loads(p.stdout)
    def test_real_agreement_conjugation_and_participle_errors(self):
        r=self.invoke(['Les enfants joue dans le jardin.','Elle est aller au marché.','Ces fleurs sont belle.'])
        for row,word in zip(r['rows'],('joue','aller','belle')):self.assertIn(word,[e['text'] for e in row['errors']])
        self.assertEqual(r['calls'],0)
    def test_clean_sentences_have_no_marks(self):
        r=self.invoke(['Les enfants jouent dans le jardin.','Il mange une pomme.','Ces fleurs sont belles.',
            "Ces assurés attendent l'avis de l'expert.", "L'enfant joue dans le jardin.",
            "Il viendra s'il fait beau.", 'Il répond : "Tout va bien."', 'Il attend encore...'])
        self.assertTrue(all(not row['errors'] for row in r['rows']));self.assertEqual(r['calls'],0)
    def test_real_errors_remain_with_straight_apostrophes(self):
        r=self.invoke(["L'enfant joue avec ses ami.", "Ces assurés attendes l'avis de l'expert."])
        for row,word in zip(r['rows'],('ami','attendes')):
            self.assertIn(word,[e['text'] for e in row['errors']])
            self.assertNotIn('apostrophe_typographique',[e['rule'] for e in row['errors']])
        self.assertEqual(r['calls'],0)
    def test_utf16_offsets_match_actual_js_substrings(self):
        r=self.invoke(['Ces fleurs sont belle 🌼.','Elle est aller au marché.'])
        for row in r['rows']:
            data=row['text'].encode('utf-16-le')
            for error in row['errors']:self.assertEqual(data[2*error['start']:2*error['end']].decode('utf-16-le'),error['text'])
    def test_unchanged_build_reused(self):
        result=build(self.output,ARCHIVE,'#sentence')
        self.assertEqual(result['status'],'existing_intact_bundle_reused')
    def test_edited_script_preserved(self):
        p=self.output/'voltaire-local.user.js';p.write_text('USER EDIT')
        with self.assertRaisesRegex(ValueError,'edited'):build(self.output,ARCHIVE,'#sentence')
        self.assertEqual(p.read_text(),'USER EDIT')
    def test_changed_selector_needs_new_revision(self):
        with self.assertRaisesRegex(ValueError,'Changed inputs'):build(self.output,ARCHIVE,'#different')
    def test_existing_unowned_output_preserved(self):
        p=self.root/'owned';p.mkdir();(p/'note.txt').write_text('keep')
        with self.assertRaisesRegex(ValueError,'preserved'):build(p,ARCHIVE)
        self.assertEqual((p/'note.txt').read_text(),'keep')
    def test_generated_userscript_has_no_external_resources_and_is_valid_js(self):
        p=self.output/'voltaire-local.user.js';text=p.read_text()
        self.assertNotIn('// @require',text);self.assertNotIn('// @downloadURL',text)
        self.assertIn('// @inject-into  content',text)
        self.assertIn('// @match        https://apprentissage.appli3.projet-voltaire.fr/*',text)
        self.assertIn('// @match        https://compte.groupe-voltaire.fr/*',text)
        self.assertNotIn('// @match        *://*/*',text)
        self.assertIn('DISPLAY_MS = 800',text)
        self.assertIn('// @version      1.3.0',text)
        subprocess.run(['node','--check',str(p)],check=True,capture_output=True)


if __name__=='__main__':unittest.main()
