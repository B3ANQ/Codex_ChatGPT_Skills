---
name: create-printable-3d-model
description: Create, dimension, modify and validate editable 3D models intended for physical 3D printing. Use for printable objects, replacement parts, enclosures, brackets, mounts, assemblies, STL/3MF exports, CAD files, fit tolerances and printability repairs. Capture real dimensions and printer/material constraints, model parametrically, produce actual geometry and distinguish digital checks from a physically calibrated fit. Apply at project start or to existing CAD and meshes at any stage.
---

# Printable 3D Models

## Deliverable contract

Create a real, editable **dimensioned model**, then export and inspect actual printable geometry when a compatible modeling tool is available. Deliver the native/parametric source, STL or unit-aware 3MF where supported, a dimension table, print orientation and a short validation record. Export STEP additionally when the CAD kernel supports it and editable solid exchange is useful. A picture, GLB preview, prompt, source script or renamed file is not a validated print export.

Use this skill **at the beginning of a new project or at any stage of an existing project**. Preserve existing CAD constraints, assemblies, reference geometry, print profiles and user edits. Integrate with compatible tools already in place; do not require restarting or rebuilding the project.

Use millimetres internally unless the project requires another explicit unit system. Distinguish design dimensions, intended assembly clearance, mesh approximation tolerance, printer compensation and physical acceptance tolerance. Never promise a perfect first print or infer real-world dimensions from an unscaled image.

## 1. Inspect before changing anything

Read project instructions and examine existing source models, meshes, drawings, measured references, assembly datums, slicer profiles and previous test results. Identify new versus existing work, current units/scale, revision and export convention. Detect available CAD/mesh tools and their versions; inspect executable paths and actual import/export capabilities rather than assuming a tool is installed.

Read [dimensions-and-fit.md](references/dimensions-and-fit.md) before functional or mating geometry. Establish:

- Purpose, shape, overall dimensions, coordinate system and essential features: holes, center distances, pockets, threads, clips, mating surfaces and clearances.
- Which measurements are supplied, inferred, manufacturer-specified or provisional. Reuse dimensions already provided; do not ask for approval again merely to repeat them.
- Printer/process (FDM/FFF, resin or another named process), usable build volume, material and calibrated profile. For FDM, nozzle/extrusion width and layer height; for resin, the actual printer/resin profile and post-cure behavior.
- Required fit, loads, environment and accessible assembly/fastener directions when relevant.

Ask only for missing information that changes geometry, compatibility or fit. If critical measurements are missing, continue independent inspection and prepare a parameterized draft, but do not guess the final mating geometry or call it print-ready. For a decorative concept without critical fits, state provisional scale/process choices and allow later revision. A single unscaled photo cannot establish depth or hidden features; request measured references when needed.

Record the brief in the project's existing format. If none exists, adapt [design-brief.example.json](assets/design-brief.example.json); it is an example, not a required application schema or a confirmed print profile.

## 2. Choose and build the actual modeling path

Read [modeling-and-export.md](references/modeling-and-export.md). Prefer an available parametric CAD engine for dimension-critical parts: existing native CAD, FreeCAD, CadQuery/build123d or OpenSCAD as appropriate. For sculptural/organic objects use available mesh tools, then establish scale, solid thickness and printable topology. Preserve the editable original before remeshing or repairs.

Use named dimension parameters and constraints instead of scattered numeric literals. Keep nominal mating sizes separate from clearance and compensation values. Specify the datum for each critical feature. Add assertions for positive dimensions, sufficient remaining material, hole separation and valid geometric relationships. Model real solid walls, join intended bodies with proper booleans and avoid coincident faces or zero-thickness connections.

Use [mounting-plate.scad](assets/mounting-plate.scad) only as an example of parameterization, explicit diametral clearance and assertions. Replace its geometry and example values to suit the requested object; do not turn every request into a mounting plate.

For image/AI-generated meshes, treat generated geometry as a starting surface. Verify scale and rebuild critical mechanical interfaces in dimensioned CAD. Do not equate visual similarity, texture quality or a generative tool's successful response with dimensional accuracy.

## 3. Design for the actual printing process

Read [printability.md](references/printability.md). Choose orientation based on loads, visible surfaces, layer direction, supports and bed contact. Check walls, floors, small features, holes, bridges, overhangs, attachment points, tool access and assembly order against the real profile. Keep detachable parts distinct and check each part plus the assembled fit.

Fit within usable printer space including the chosen orientation and allowances for brims/supports. Split large objects deliberately with dimensioned joints when needed; do not shrink a functional part to fit the bed. For resin, examine islands, drainage/venting, trapped liquid and curing-related dimensional change. Do not apply a generic FDM wall or tolerance rule to resin.

Use profile/calibration evidence for clearance and compensation. With no calibration, label values provisional and design a small representative fit coupon before committing to a large part. Do not apply global shrinkage, hole expansion or elephant-foot compensation in both CAD and slicer without accounting for the combined result.

## 4. Export, measure and inspect

Export from evaluated geometry at a documented tessellation tolerance appropriate for the smallest critical features. Apply or explicitly preserve transforms and units. Measure the actual export, including bounding box **and critical internal dimensions**; use CAD queries, section measurements or a dimensioned drawing for hole diameters/spacing and wall thickness. A bounding-box match alone cannot verify them.

For an STL, run the bundled read-only checker (Python 3.9+, no third-party packages):

```sh
python3 <skill>/scripts/inspect_stl.py <part.stl> --units mm \
  --expected-mm <X> <Y> <Z> --tolerance-mm <mesh-comparison-tolerance> \
  --build-volume-mm <usable-X> <usable-Y> <usable-Z>
```

Pass the export's **known** units; STL does not store them. The script checks finite coordinates, basic edge topology/winding, degenerate/duplicate faces, signed volume and axis-aligned dimensions. It does not repair or rescale anything. Its exit codes are 0 (basic checks passed), 1 (geometry/dimension checks failed), 2 (input/parse error). Read its warnings. It does **not** detect self-intersections, all vertex manifold defects, minimum wall thickness, hole accuracy, strength or slicer feasibility. Multiple shells need interpretation; cavities and separate parts can be intentional.

Use capable CAD/mesh checks for those additional properties. Fix failures in a new revision, then re-export and remeasure affected features. Never let automatic repair silently remove holes, merge assembly parts or change a critical dimension.

When a compatible slicer is available, import with the actual printer/material profile, check scale at 100%, inspect layers for missing walls, unsupported starts, unwanted solids/voids and collisions, and record the selected orientation/support strategy. Report unperformed slicing explicitly. Do not issue machine-specific G-code or start a printer without the matching machine profile and a request for that operation.

## 5. Deliver with evidence and honest status

Use the project's output convention; otherwise save under `3D_Models/<part-id>/v001/` and increment revisions. Include:

- Editable source and actual exported geometry, identifying which files really exist.
- Dimension table with units, datums, nominal/modeled values and required physical tolerance; include checks of essential internal features.
- Preview or dimensioned orthographic views when a rendering tool is available, with orientation and part labels. Visuals supplement measurements.
- Brief/profile, modeling/export tool versions, file hashes or revision links, check results, unresolved assumptions and next steps in `validation.md` or the existing report format.
- Process-specific orientation/support guidance and fit-coupon recommendation when calibration is still needed.

Separate statuses: **draft/source only**, **geometry checked**, **slicer checked**, **physically fit-tested**. Use only a status supported by performed checks. A successful mesh check does not mean slicer checked; a sliced file does not prove a calibrated fit or load capacity. Record printed measurements and actual mating tests before claiming physically verified accuracy.

## New project integration

Start from the brief and available tools, establish units/datums and a reusable parameter set, create the source model, then export, measure and inspect it. Keep model work separate from unrelated application code. Create only resources needed by the requested object; installing this skill alone does not require installing a CAD application.

## Existing project integration

Identify the authoritative CAD/source revision, assemblies, existing dimensions and manufacturing constraints. Preserve approved interfaces and regenerate dependent geometry from the existing parameter system. If only a mesh exists, establish scale and inspect it before repairs or reverse engineering. Compare before/after key dimensions and preserve the original. Add missing validation/export steps without replacing a working pipeline or its formats.

## Reruns, prerequisites and completion

On rerun, inspect current files and previous measurements; reuse unchanged source/assets and update only affected features, exports and checks. Never overwrite user edits, last approved geometry or prior evidence. A changed input, profile, orientation or export tolerance invalidates related evidence. New physical measurements must update the calibration and dependent parameters explicitly.

Require a compatible CAD/mesh engine for actual geometry generation/export; Python 3.9+ only suffices for the bundled STL check. A slicer is needed for slicer validation and a printer/calibrated process plus measured tests for physical accuracy. If a tool is missing, identify it and finish the source/brief that can be prepared; do not fabricate an STL or claim export/testing succeeded. Do not install tools, upload private CAD or invoke paid generation without the relevant authorization.

Treat the digital design as complete when supplied requirements are represented, the native source is editable, actual exports are measured and basic plus relevant feature checks pass, and remaining process validation is named. Treat a print/fit as validated only after the actual physical checks. For load-bearing or otherwise critical parts, establish the applicable load/test requirements before asserting suitability; printability alone is not structural certification.
