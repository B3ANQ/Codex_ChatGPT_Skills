#!/usr/bin/env python3
"""Read-only STL topology and bounding-box checks. Python 3.9+, stdlib only.
STL has no units: --units is the caller's explicit interpretation, not detection.
This is not a self-intersection, thickness, strength or slicer validator.
"""
import argparse
from collections import Counter
import hashlib
import json
import math
from pathlib import Path
import struct
import sys

MAX_TRIANGLES = 500_000
SCALE_MM = {'mm': 1.0, 'cm': 10.0, 'm': 1000.0, 'inch': 25.4}


def finite(values):
    if not all(math.isfinite(v) for v in values):
        raise ValueError('Non-finite STL coordinate or normal.')
    return values


def read_stl(path):
    data = Path(path).read_bytes()
    if len(data) >= 84:
        count = struct.unpack_from('<I', data, 80)[0]
        if len(data) == 84 + 50 * count:
            if not 0 < count <= MAX_TRIANGLES:
                raise ValueError('STL triangle count must be between 1 and %d.' % MAX_TRIANGLES)
            triangles = []
            for i in range(count):
                values = finite(struct.unpack_from('<12fH', data, 84 + i * 50)[:12])
                triangles.append(tuple(tuple(values[j:j + 3]) for j in (3, 6, 9)))
            return triangles, 'binary', hashlib.sha256(data).hexdigest()
    try:
        lines = data.decode('ascii').splitlines()
    except UnicodeDecodeError as error:
        raise ValueError('Invalid binary STL size/count or unsupported ASCII encoding.') from error
    state = 'header'
    triangles = []
    vertices = []
    for raw in lines:
        line = raw.strip()
        if not line:
            continue
        words = line.split()
        if state == 'header' and words[0] == 'solid':
            state = 'body'
        elif state == 'body' and words[:2] == ['facet', 'normal'] and len(words) == 5:
            finite(tuple(float(v) for v in words[2:])); state = 'outer'
        elif state == 'outer' and words == ['outer', 'loop']:
            vertices = []; state = 'vertices'
        elif state == 'vertices' and words[0] == 'vertex' and len(words) == 4 and len(vertices) < 3:
            vertices.append(finite(tuple(float(v) for v in words[1:])))
        elif state == 'vertices' and words == ['endloop'] and len(vertices) == 3:
            state = 'facet_end'
        elif state == 'facet_end' and words == ['endfacet']:
            triangles.append(tuple(vertices)); state = 'body'
            if len(triangles) > MAX_TRIANGLES:
                raise ValueError('STL exceeds supported triangle count.')
        elif state == 'body' and words[0] == 'endsolid':
            state = 'done'
        else:
            raise ValueError('Malformed ASCII STL near: ' + line[:100])
    if state != 'done' or not triangles:
        raise ValueError('Incomplete or empty ASCII STL.')
    return triangles, 'ascii', hashlib.sha256(data).hexdigest()


def subtract(a, b):
    return tuple(x - y for x, y in zip(a, b))


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def dot(a, b):
    return sum(x*y for x, y in zip(a, b))


def inspect(path, units, expected=None, tolerance=0.05, build_volume=None):
    if units not in SCALE_MM:
        raise ValueError('Explicit supported units are required.')
    if not math.isfinite(tolerance) or tolerance < 0:
        raise ValueError('Comparison tolerance must be finite and nonnegative.')
    for values in (expected, build_volume):
        if values is not None and (len(values) != 3 or not all(math.isfinite(v) and v > 0 for v in values)):
            raise ValueError('Expected dimensions and build volume need three finite positive values in mm.')
    triangles, encoding, sha = read_stl(path)
    scale = SCALE_MM[units]
    triangles = [tuple(tuple(v*scale for v in p) for p in t) for t in triangles]
    if not all(math.isfinite(v) for t in triangles for p in t for v in p):
        raise ValueError('Unit conversion overflow.')
    points = set(p for triangle in triangles for p in triangle)
    minimum = [min(p[axis] for p in points) for axis in range(3)]
    maximum = [max(p[axis] for p in points) for axis in range(3)]
    dimensions = [b-a for a, b in zip(minimum, maximum)]
    origin = tuple(a + (b-a)/2 for a, b in zip(minimum, maximum))
    ids = {p: i for i, p in enumerate(sorted(points))}
    edges = {}; faces = Counter(); area = 0.0; volumes = []; degenerate = 0
    parents = list(range(len(triangles)))
    def find(i):
        while parents[i] != i:
            parents[i] = parents[parents[i]]; i = parents[i]
        return i
    def union(a, b):
        parents[find(b)] = find(a)
    for i, triangle in enumerate(triangles):
        a, b, c = triangle
        normal = cross(subtract(b, a), subtract(c, a))
        twice_area = math.sqrt(dot(normal, normal))
        if not math.isfinite(twice_area):
            raise ValueError('Coordinate range exceeds numeric support.')
        if twice_area <= 1e-12:
            degenerate += 1
        area += twice_area / 2
        volumes.append(dot(subtract(a, origin), cross(subtract(b, origin), subtract(c, origin))) / 6)
        indexes = [ids[p] for p in triangle]
        faces[tuple(sorted(indexes))] += 1
        for x, y in zip(indexes, indexes[1:] + indexes[:1]):
            key = (min(x, y), max(x, y)); direction = 1 if x < y else -1
            if key in edges:
                item = edges[key]; union(i, item[2]); item[0] += 1; item[1] += direction
            else:
                edges[key] = [1, direction, i]
    boundary = sum(count == 1 for count, _, _ in edges.values())
    nonmanifold = sum(count > 2 for count, _, _ in edges.values())
    winding = sum(count == 2 and direction != 0 for count, direction, _ in edges.values())
    duplicate = sum(n-1 for n in faces.values())
    components = len({find(i) for i in range(len(triangles))})
    volume = math.fsum(volumes)
    errors = []
    for count, name in ((degenerate, 'degenerate triangles'), (duplicate, 'duplicate faces'),
                        (boundary, 'boundary edges'), (nonmanifold, 'non-manifold edges'), (winding, 'inconsistent edge winding')):
        if count:
            errors.append('%d %s.' % (count, name))
    if not math.isfinite(volume) or volume <= 1e-12:
        errors.append('Signed volume is non-positive or too small; check geometry and outward winding.')
    delta = [actual-target for actual, target in zip(dimensions, expected)] if expected else None
    if delta is not None and any(abs(v) > tolerance for v in delta):
        errors.append('Bounding-box dimensions differ from the expected dimensions.')
    fits = all(d <= b for d, b in zip(dimensions, build_volume)) if build_volume else None
    if fits is False:
        errors.append('Dimensions exceed the supplied build volume in the current axis orientation.')
    warnings = ['STL units were asserted by the caller, not detected.',
                'No self-intersection, vertex-manifoldness, wall-thickness, internal-feature, strength or slicer checks performed.']
    if components > 1:
        warnings.append('Multiple edge-connected shells: inspect separate parts, cavities, overlaps and accidental floating geometry.')
    return {'file': str(Path(path).resolve()), 'sha256': sha, 'encoding': encoding,
            'interpreted_source_units': units, 'measurement_units': 'mm', 'triangles': len(triangles),
            'bounds_mm': {'min': minimum, 'max': maximum}, 'dimensions_mm': dimensions,
            'signed_volume_mm3': volume, 'surface_area_mm2': area, 'edge_connected_shells': components,
            'degenerate_triangles': degenerate, 'duplicate_faces': duplicate, 'boundary_edges': boundary,
            'nonmanifold_edges': nonmanifold, 'inconsistent_edges': winding,
            'expected_dimensions_mm': expected, 'dimension_delta_mm': delta, 'comparison_tolerance_mm': tolerance,
            'fits_build_volume_in_current_orientation': fits, 'basic_checks_passed': not errors,
            'physical_print_validation': 'not_performed', 'errors': errors, 'warnings': warnings}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('stl', type=Path)
    parser.add_argument('--units', required=True, choices=SCALE_MM)
    parser.add_argument('--expected-mm', nargs=3, type=float, metavar=('X', 'Y', 'Z'))
    parser.add_argument('--tolerance-mm', type=float, default=0.05, help='Mesh bounding-box comparison only; not printer accuracy.')
    parser.add_argument('--build-volume-mm', nargs=3, type=float, metavar=('X', 'Y', 'Z'))
    args = parser.parse_args()
    try:
        result = inspect(args.stl, args.units, args.expected_mm, args.tolerance_mm, args.build_volume_mm)
    except (OSError, ValueError, OverflowError) as error:
        print(json.dumps({'basic_checks_passed': False, 'errors': [str(error)]}), file=sys.stdout)
        return 2
    print(json.dumps(result, indent=2, allow_nan=False))
    return 0 if result['basic_checks_passed'] else 1


if __name__ == '__main__':
    sys.exit(main())
