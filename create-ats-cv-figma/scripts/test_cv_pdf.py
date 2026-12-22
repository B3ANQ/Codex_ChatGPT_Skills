#!/usr/bin/env python3
"""Exercise actual PDF rendering/extraction and meaningful failure cases."""
import copy
import json
from pathlib import Path
import tempfile
import unittest
from cv_pdf import audit,render,segments


def fixture():
    # Fictional test data, never a claim about the user.
    return {'identity':{'name':'Amina Laurent','headline':'Coordinatrice de projets numériques',
        'contacts':[{'label':'Email','value':'amina@example.org'},{'label':'Ville','value':'Lyon, France'}]},
        'sections':[
            {'id':'profile','heading':'Profil','items':[{'paragraphs':['Coordination de projets et documentation des méthodes.']} ]},
            {'id':'experience','heading':'Expérience professionnelle','items':[{'title':'Coordinatrice de projet',
                'subtitle':'Atelier Démonstration','dates':'2024 - 2025','location':'Lyon',
                'bullets':['Organisation des ateliers et suivi des livrables.',
                    'Documentation des intégrations C++, C# et .NET.']} ]},
            {'id':'education','heading':'Formation','items':[{'title':'Licence de gestion','dates':'2023',
                'subtitle':'École de démonstration'}]}],
        'photo':{'path':None,'include_in_design':True,'include_in_application':False},
        'review':{'unverified_fields':[]}}


class PDFTests(unittest.TestCase):
    def setUp(self):
        self.tmp=tempfile.TemporaryDirectory();self.root=Path(self.tmp.name)
        self.data=fixture();self.source=self.root/'resume.json';self.write(self.data)
    def tearDown(self):self.tmp.cleanup()
    def write(self,data):self.source.write_text(json.dumps(data,ensure_ascii=False),encoding='utf-8')
    def pdf(self):
        path=self.root/'cv.pdf';render(self.source,path);return path
    def test_roundtrip_preserves_accents_technology_and_order(self):
        report=audit(self.pdf(),self.source)
        self.assertEqual(report['status'],'text_checks_passed_review_pending')
        self.assertTrue(all(c['passed'] for c in report['extraction'].values()))
        self.assertAlmostEqual(report['page_sizes_pt'][0][0],595.28,places=1)
        self.assertAlmostEqual(report['page_sizes_pt'][0][1],841.89,places=1)
    def test_changed_reference_is_detected(self):
        pdf=self.pdf();self.data['identity']['headline']='Ingénieure systèmes';self.write(self.data)
        result=audit(pdf,self.source)
        self.assertEqual(result['status'],'text_checks_failed')
        self.assertIn('identity.headline',result['extraction']['default']['missing_segments'])
    def test_reading_order_detected_when_all_text_exists(self):
        pdf=self.pdf();self.data['sections'].reverse();self.write(self.data)
        result=audit(pdf,self.source)
        self.assertEqual(result['status'],'text_checks_failed')
        self.assertTrue(result['extraction']['default']['out_of_order_segments'])
    def test_image_only_pdf_is_not_mistaken_for_text(self):
        from reportlab.pdfgen import canvas
        pdf=self.root/'graphic.pdf';c=canvas.Canvas(str(pdf));c.rect(25,25,200,200,fill=True);c.showPage();c.save()
        self.assertEqual(audit(pdf,self.source)['status'],'text_checks_failed')
    def test_encrypted_pdf_rejected(self):
        from pypdf import PdfReader,PdfWriter
        w=PdfWriter();w.append_pages_from_reader(PdfReader(str(self.pdf())));w.encrypt('test-password')
        encrypted=self.root/'encrypted.pdf'
        with encrypted.open('wb') as stream:w.write(stream)
        with self.assertRaisesRegex(ValueError,'unencrypted'):audit(encrypted,self.source)
    def test_existing_export_preserved(self):
        pdf=self.pdf();original=pdf.read_bytes()
        with self.assertRaisesRegex(ValueError,'preserved'):render(self.source,pdf)
        self.assertEqual(original,pdf.read_bytes())
    def test_unverified_facts_and_duplicate_sections_rejected(self):
        data=copy.deepcopy(self.data);data['review']['unverified_fields']=['Confirm graduation date']
        with self.assertRaises(ValueError):segments(data)
        data=copy.deepcopy(self.data);data['sections'].append(data['sections'][0])
        with self.assertRaisesRegex(ValueError,'Duplicate section'):segments(data)
    def test_known_portal_size_limit(self):
        self.assertEqual(audit(self.pdf(),self.source,max_bytes=1)['status'],'text_checks_failed')


if __name__=='__main__':unittest.main()
