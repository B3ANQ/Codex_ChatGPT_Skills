# Modeling tools, exports and evidence

## Detect and choose the existing route

Inspect installed executables, Python modules and existing project files. Use the existing native model as the authority where possible. Do not install or download a full CAD stack merely to check a brief. Explain the missing dependency when export cannot run.

| Route | Suitable use | Requirements and evidence |
| --- | --- | --- |
| Existing CAD / FreeCAD / CadQuery / build123d | Dimensioned solids, constraints, assemblies and feature measurements | Actual compatible application/kernel; run the build, verify solid validity and query critical dimensions. STEP export only when supported. |
| OpenSCAD | Programmatic solids, repeated patterns, boolean parts | Actual OpenSCAD executable; evaluate/export geometry, not only the fast preview. Tessellate circles finely enough for the interface. Does not provide a native STEP solid export. |
| Blender or another mesh editor | Organic/sculptural models, mesh repair | Actual mesh engine; establish units, apply transforms and check solid thickness, topology, intersections and export scale. |
| Generated mesh / GLB | Visual starting shape | Obtain actual geometry; reconstruct dimensional interfaces and verify manufacturing constraints. Texture/preview appearance does not validate printable solids. |

No modeling application is bundled with this skill. The Python STL inspector is a checker, not a general CAD kernel or a model generator.

## Executable OpenSCAD example

The bundled `assets/mounting-plate.scad` defines a 40 × 20 × 3 mm plate with two holes at 24 mm center distance, centered along Y. Hole centers are X=8 and X=32 mm, Y=10 mm. The modeled hole diameter is 4.4 mm; nominal screw diameter is 4 mm plus an illustrative 0.4 mm **diametral** gap. All are example values to replace for the real brief.

When OpenSCAD is available, export to a **new output path** after inspecting the source:

```sh
openscad -o <new-directory>/mounting-plate.stl <skill>/assets/mounting-plate.scad
python3 <skill>/scripts/inspect_stl.py <new-directory>/mounting-plate.stl \
  --units mm --expected-mm 40 20 3 --tolerance-mm 0.01
```

Create the output directory first; keep it separate from the skill assets. Capture the build log and return status. Consult the installed tool's help/current official documentation for format-specific options. If the GUI app is installed but the executable is absent from PATH, locate its documented executable; do not call an invented command.

The 0.01 mm comparison limit above checks only digital outer dimensions. It says nothing about the printed hole fit. Measure the actual CAD/mesh hole diameter and pitch separately. A source assertion checks parameter logic, not the geometry of a successfully exported file.

## Mesh inspection details

`inspect_stl.py` accepts a single-solid ASCII STL or a standard binary STL, including a binary header beginning with `solid`. It rejects empty, malformed, non-finite and unsupported oversized inputs (more than 500,000 triangles). For larger/complex meshes use a capable CAD/mesh library. It does not overwrite input or generate repaired meshes.

Vertices are matched by exact coordinates after explicit unit interpretation; no automatic welding, rounding or rescaling occurs. Boundary/non-manifold edges, inconsistent edge winding and degenerate/duplicate triangles fail. Negative/zero signed volume fails. Multiple edge-connected shells generate a warning, not automatic deletion; understand cavities, separate parts and accidental overlapping shells. An outward-looking edge-valid mesh can still self-intersect, contain intersecting shells or have a non-manifold vertex. Use stronger geometric checks and actual slicing before claiming those properties are valid.

`--expected-mm X Y Z` compares dimensions in file axes, using an absolute `--tolerance-mm`. `--build-volume-mm X Y Z` compares the current envelope only, without orientation search or support/bed-position modeling. `--units inch` interprets source coordinates as inches for measurement in mm; it does not modify the source STL or make a slicer import it correctly. Export a properly converted model if a millimetre STL is required.

Capture JSON stdout as evidence only to a fresh report file. The result includes the source SHA-256, measurements, exact checks performed and warnings; `basic_checks_passed` deliberately does not mean print-ready. Do not remove warnings from the user-facing report.

## Revision and completion record

Keep brief, source model, exported geometry, preview/drawing and validation together under the same part ID/revision. Use separate files for assembly parts and retain their relative placement/datum convention. When a dimension, material, compensation or export tolerance changes, regenerate related exports and invalidate old measurements; retain prior revisions.

Record the chosen model units, transforms, native tool/version, mesh settings, actual measurements and any pending slicer/physical tests. Do not create a file with a format extension unless its actual contents match that format. Never declare "physically fit-tested" without measured printed evidence.

## Primary reference

[OpenSCAD command-line documentation](https://files.openscad.org/documentation/manual/Using_OpenSCAD_in_a_command_line_environment.html) and the [official CLI manual source](https://github.com/openscad/openscad/blob/master/doc/openscad.1.in) describe command-line export. Consult documentation for the installed version, especially supported output formats.
