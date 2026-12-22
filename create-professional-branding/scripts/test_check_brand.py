import json
from pathlib import Path
import tempfile
import unittest
from check_brand import check,contrast,rgb,load


class BrandChecks(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.svg=self.root/'logo.svg';self.svg.write_text('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 64 64"><path d="M8 8H56V56H8Z"/></svg>')
        self.data={'brand_name':'Fictional test identity','colors':{'ink':'#000','paper':'#fff'},
            'contrast_pairs':[{'foreground':'ink','background':'paper','usage':'body_text'}],
            'fonts':[{'family':'Test font','source':'Local test fixture','license':'Fixture documentation only'}],
            'exports':[{'id':'primary','kind':'svg','path':'logo.svg'}],'review':{'pending':[]}}
        self.path=self.root/'brand.json'
    def tearDown(self):self.tmp.cleanup()
    def run_check(self,release=True):
        self.path.write_text(json.dumps(self.data));return check(self.path,release)
    def test_known_contrast_endpoints(self):
        self.assertAlmostEqual(contrast('#000','#FFF'),21)
        self.assertAlmostEqual(contrast('#abc','#aabbcc'),1)
        self.assertAlmostEqual(contrast('#fff','#000'),21)
    def test_invalid_alpha_not_silently_ignored(self):
        for color in ('#ffff','rgba(0,0,0,.5)','#12345','transparent'):
            with self.assertRaises(ValueError):rgb(color)
    def test_actual_relative_vector_export_and_release(self):
        report=self.run_check()
        self.assertFalse(report['errors']);self.assertEqual(report['exports'][0]['bytes'],self.svg.stat().st_size)
        self.assertTrue(report['not_verified'])
    def test_contrast_failure_is_not_rounded_into_a_pass(self):
        self.data['colors']['ink']='#777777'
        self.assertTrue(self.run_check()['errors'])
    def test_pending_decisions_block_release_but_remain_draft_warnings(self):
        self.data['review']['pending']=['Inspect 16px rendering']
        self.assertTrue(self.run_check()['errors'])
        self.assertFalse(self.run_check(False)['errors']);self.assertTrue(self.run_check(False)['warnings'])
    def test_raster_wrapper_is_not_a_release_vector_logo(self):
        self.svg.write_text('<svg viewBox="0 0 64 64"><image href="data:image/png;base64,abc"/></svg>')
        self.assertTrue(any('Raster' in e for e in self.run_check()['errors']))
    def test_live_text_and_external_vector_references_block_portable_exports(self):
        self.svg.write_text('<svg viewBox="0 0 64 64"><text>Brand</text><use href="other.svg#mark"/></svg>')
        report=self.run_check();self.assertTrue(any('Live text' in e for e in report['errors']))
        self.assertTrue(any('reference' in e for e in report['errors']))
    def test_missing_export_and_invalid_viewbox(self):
        self.data['exports'][0]['path']='absent.svg';self.assertTrue(self.run_check()['errors'])
        self.data['exports'][0]['path']='logo.svg'
        self.svg.write_text('<svg viewBox="0 0 -1 NaN"><path d="M0 0L1 1"/></svg>')
        self.assertTrue(self.run_check()['errors'])
    def test_duplicate_tokens_rejected(self):
        self.path.write_text('{"colors":{"ink":"#000","ink":"#fff"}}')
        with self.assertRaises(ValueError):load(self.path)


if __name__=='__main__':unittest.main()
