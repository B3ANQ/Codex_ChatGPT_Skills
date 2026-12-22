#!/usr/bin/env python3
"""Deterministic geometry fixtures for the bundled read-only STL checker."""
import json
from pathlib import Path
import struct
import subprocess
import sys
import tempfile
import unittest
from inspect_stl import inspect, read_stl


def box(size=(10, 20, 30), offset=(0, 0, 0)):
    x, y, z = size
    vertices = [(0,0,0),(x,0,0),(x,y,0),(0,y,0),(0,0,z),(x,0,z),(x,y,z),(0,y,z)]
    vertices = [tuple(a+b for a,b in zip(p,offset)) for p in vertices]
    quads = [(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)]
    return [tuple(vertices[i] for i in tri) for a,b,c,d in quads for tri in ((a,b,c),(a,c,d))]


def write_binary(path, triangles, header=b'Test STL'):
    path.write_bytes(header.ljust(80,b' ')[:80]+struct.pack('<I',len(triangles))+
                     b''.join(struct.pack('<12fH',0,0,0,*(v for p in t for v in p),0) for t in triangles))


def write_ascii(path, triangles):
    lines=['solid test']
    for tri in triangles:
        lines+=['facet normal 0 0 0','outer loop']
        lines+=['vertex '+' '.join(str(v) for v in p) for p in tri]
        lines+=['endloop','endfacet']
    path.write_text('\n'.join(lines+['endsolid test'])+'\n')


class MeshTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.path=Path(self.temp.name)/'part.stl'
    def tearDown(self):
        self.temp.cleanup()
    def measure(self, triangles, **options):
        write_binary(self.path,triangles)
        return inspect(self.path,'mm',**options)
    def test_exact_box_dimensions_volume_area(self):
        report=self.measure(box(),expected=[10,20,30],build_volume=[100,100,100])
        self.assertTrue(report['basic_checks_passed']);self.assertEqual(report['dimensions_mm'],[10,20,30])
        self.assertAlmostEqual(report['signed_volume_mm3'],6000);self.assertAlmostEqual(report['surface_area_mm2'],2200)
        self.assertEqual(report['physical_print_validation'],'not_performed')
    def test_ascii_binary_equivalence_and_solid_binary_header(self):
        write_ascii(self.path,box());a=inspect(self.path,'mm')
        write_binary(self.path,box(),b'solid binary header');b=inspect(self.path,'mm')
        self.assertEqual(a['dimensions_mm'],b['dimensions_mm']);self.assertTrue(a['basic_checks_passed']);self.assertTrue(b['basic_checks_passed'])
    def test_missing_face(self):
        r=self.measure(box()[:-1]);self.assertEqual(r['boundary_edges'],3);self.assertFalse(r['basic_checks_passed'])
    def test_flipped_face(self):
        ts=box();ts[0]=tuple(reversed(ts[0]));r=self.measure(ts)
        self.assertGreater(r['inconsistent_edges'],0);self.assertFalse(r['basic_checks_passed'])
    def test_inward_box(self):
        r=self.measure([tuple(reversed(t)) for t in box()]);self.assertFalse(r['basic_checks_passed']);self.assertLess(r['signed_volume_mm3'],0)
    def test_duplicate_and_nonmanifold(self):
        ts=box();r=self.measure(ts+[ts[0]])
        self.assertEqual(r['duplicate_faces'],1);self.assertEqual(r['nonmanifold_edges'],3);self.assertFalse(r['basic_checks_passed'])
    def test_degenerate(self):
        r=self.measure(box()+[((0,0,0),(0,0,0),(1,0,0))]);self.assertEqual(r['degenerate_triangles'],1);self.assertFalse(r['basic_checks_passed'])
    def test_units_are_explicit_and_converted_for_measurement_only(self):
        write_binary(self.path,box((1,2,3)));before=self.path.read_bytes()
        r=inspect(self.path,'inch',expected=[25.4,50.8,76.2],tolerance=1e-7)
        self.assertTrue(r['basic_checks_passed']);self.assertEqual(self.path.read_bytes(),before)
        with self.assertRaises(ValueError):inspect(self.path,'unknown')
    def test_dimension_mismatch_and_printer_envelope(self):
        r=self.measure(box(),expected=[10,20,31],build_volume=[9,20,30])
        self.assertFalse(r['basic_checks_passed']);self.assertFalse(r['fits_build_volume_in_current_orientation']);self.assertEqual(r['dimension_delta_mm'],[0,0,-1])
    def test_absolute_tolerance(self):
        self.assertTrue(self.measure(box(),expected=[10.02,20,30],tolerance=.03)['basic_checks_passed'])
        self.assertFalse(self.measure(box(),expected=[10.02,20,30],tolerance=.01)['basic_checks_passed'])
    def test_translation_preserves_volume_and_extent(self):
        r=self.measure(box(offset=(10000,-2000,300)));self.assertAlmostEqual(r['signed_volume_mm3'],6000);self.assertEqual(r['dimensions_mm'],[10,20,30])
    def test_multiple_shells_warn_without_claiming_intersection_check(self):
        r=self.measure(box()+box(offset=(5,5,5)))
        self.assertEqual(r['edge_connected_shells'],2);self.assertTrue(r['basic_checks_passed'])
        self.assertTrue(any('overlaps' in w for w in r['warnings']))
        self.assertTrue(any('self-intersection' in w for w in r['warnings']))
    def test_nonfinite_data(self):
        ts=box();ts[0]=((float('nan'),0,0),ts[0][1],ts[0][2]);write_binary(self.path,ts)
        with self.assertRaises(ValueError):read_stl(self.path)
    def test_empty_truncated_and_malformed_files(self):
        for data in (b'',b'\0'*84,b'solid x\nendsolid x\n',b'solid x\nvertex 0 0 0\nendsolid x\n'):
            self.path.write_bytes(data)
            with self.assertRaises(ValueError):read_stl(self.path)
        write_binary(self.path,box());self.path.write_bytes(self.path.read_bytes()[:-1])
        with self.assertRaises(ValueError):read_stl(self.path)
    def test_invalid_comparison_arguments(self):
        write_binary(self.path,box())
        for args in ({'tolerance':float('nan')},{'tolerance':-1},{'expected':[0,1,1]},{'build_volume':[1,float('inf'),1]}):
            with self.assertRaises(ValueError):inspect(self.path,'mm',**args)
    def test_cli_exit_codes_and_read_only_input(self):
        write_binary(self.path,box());original=self.path.read_bytes()
        cmd=[sys.executable,str(Path(__file__).with_name('inspect_stl.py')),str(self.path)]
        p=subprocess.run(cmd+['--units','mm','--expected-mm','10','20','30'],capture_output=True,text=True)
        self.assertEqual(p.returncode,0);self.assertTrue(json.loads(p.stdout)['basic_checks_passed'])
        p=subprocess.run(cmd+['--units','mm','--expected-mm','11','20','30'],capture_output=True,text=True)
        self.assertEqual(p.returncode,1);self.assertEqual(self.path.read_bytes(),original)
        self.assertEqual(subprocess.run(cmd,capture_output=True).returncode,2)
        self.path.write_bytes(b'broken');p=subprocess.run(cmd+['--units','mm'],capture_output=True,text=True)
        self.assertEqual(p.returncode,2);self.assertFalse(json.loads(p.stdout)['basic_checks_passed'])


if __name__=='__main__':
    unittest.main()
