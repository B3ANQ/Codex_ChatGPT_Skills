# Process-aware printability

## Profile first

Read the user's current machine/material profile and prior successful prints. Use manufacturer guidance for the actual printer/resin/filament and current slicer documentation when relying on a specific feature. Do not bake generic nozzle sizes, temperatures, exposure times, overhang angles or shrinkage percentages into every model.

If the printer is unknown, record that constraint. Prepare geometry with declared provisional assumptions when useful; leave machine-specific clearance, supports and print readiness unresolved. A request to create a model does not require buying software or sending anything to a printer.

## FDM / FFF

- Relate walls, floors and small details to actual extrusion width, line count and layer height; verify that the slicer creates continuous material. A mathematically nonzero wall can still disappear when sliced.
- Orient critical loads with the intended layer structure in mind. Check notches, abrupt section changes, fastener loads and material left around holes; adding infill is not a substitute for an appropriate load path.
- Assess overhangs and bridges against calibrated cooling/material/profile performance. Identify the angle convention if giving one. Treat support contact surfaces as a finish/fit concern. Chamfers or deliberate part splits may improve a bed-facing interface.
- Consider bed contact, warping, brims and first-layer expansion. Model compensation only with evidence and coordinate it with slicer settings.
- Verify hole orientation, thread feasibility, clip flexibility and assembly access. Preserve functional dimensions when deciding orientation or splitting an oversized part.

Do not present a fixed wall thickness or a particular overhang angle as universally printable. For an uncalibrated fit, print a representative test feature first.

## Resin / SLA / MSLA

- Base feature thickness and supports on the actual resin, exposure, layer profile and loads. FDM extrusion-width rules do not apply.
- Inspect unsupported islands and changing cross-sections in the real slicer. Address peel forces, support marks and orientation around important surfaces.
- Hollow only intentionally; provide effective drainage and venting, inspect trapped liquid and closed cavities, and retain access for washing. Drain holes must exist in the actual mesh and orientation.
- Record washing/post-curing and any calibrated dimensional change. Do not invent a universal shrinkage factor, cure duration or mechanical rating.

For other additive processes, obtain the process/provider's design limits rather than reusing FDM or resin defaults.

## Build space and output inspection

Use **usable** build volume. Account for the chosen orientation, supports, brim/raft and keep-out zones. The supplied checker compares only the current axis-aligned part dimensions to a rectangular envelope; it does not place the model, include a brim, handle a circular bed or detect machine collisions.

Inspect all slices for missing thin walls, filled holes, inverted regions, isolated starts and unintended overlaps. Inspect the preview at sufficient scale to read details and internal sections. Successful slicing is evidence of a feasible toolpath, not a guarantee of surface finish, dimensional accuracy or strength.

Record physical measurements and mating results after printing. If the intended use introduces specific mechanical or environmental requirements, test those explicitly instead of claiming the part is suitable because it is watertight.

## Primary reference

[Prusa: Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) covers orientation, supports, thin features and manifold geometry. Treat its printer/profile examples as examples, not as a universal certification for another process.
