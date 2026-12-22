# Dimensions, units and assembly fit

## Establish a dimension contract

Use a table per part: feature, datum, nominal size, modeled size, required physical tolerance, measurement/source and verification result. Keep unknown values explicit. Overall X/Y/Z dimensions do not determine hole locations, inside cavity size or material left at a joint.

For reference photos, use at least a reliable measured dimension in the relevant plane and assess perspective; a ruler in a different plane is insufficient. Orthographic views and caliper measurements are preferable for functional interfaces. Do not infer hidden geometry, nominal thread pitch or an interference fit from appearance alone.

Confirm whether a quoted box size is **internal** or **external**. For a rectangular open box with uniform side thickness `t`, `outside_length = inside_length + 2*t`, `outside_width = inside_width + 2*t`. Height depends on the bottom and lid construction; do not blindly add two wall thicknesses. Model the lid, gasket and fit separately.

Use one explicit unit system throughout CAD and export. STL is unitless: record the interpretation and check the slicer's imported dimensions. 3MF can encode units, but inspect the actual file/import result. STEP/native CAD retain a richer geometric model; STEP export requires a solid CAD tool and is not accomplished by renaming an STL.

## Distinguish four different allowances

| Quantity | Meaning |
| --- | --- |
| Nominal geometry | Desired feature before manufacturing allowances, e.g. measured 10 mm shaft |
| Assembly clearance/interference | Deliberate size difference to achieve the required fit |
| Process compensation | Calibrated adjustment for hole bias, first-layer expansion, shrinkage or other measured error |
| Export/comparison tolerance | Digital tessellation or measurement comparison limit; unrelated to guaranteed printer accuracy |

For a shaft `D` and a radial gap `c`, `hole_diameter = D + 2*c`. For a **diametral** clearance `g`, `hole_diameter = D + g`. Always state which one is specified. The example uses a 4 mm nominal screw and 0.4 mm diametral clearance, giving a 4.4 mm modeled hole; these are illustrative values, not a standard clearance specification or a promise of printed size.

A mating insert width `w` with per-side clearance `c` needs an inside width `w + 2*c` before any separately justified process compensation. Sliding, loose, press and snap fits need different evidence. Do not assume nominal equal dimensions will assemble. Threads require actual major/minor diameters, pitch, thread form and engagement; an "M4-sized" hole alone is not an M4 thread. Consider inserts, captive nuts or post-drilling where suitable and explain the choice.

## Calibrate before asserting fit

Reuse calibration from the same printer, material, orientation and relevant profile. Otherwise create a small coupon with the actual interface type and orientation, explicitly labeled trial clearances, and room for measurement. Request the measured result before claiming a fit is calibrated. A decorative calibration cube is not enough to validate a snap hook or a horizontal hole.

Keep the original nominal requirement separate from the tuned CAD dimension. Example: a 10 mm target hole measures 9.8 mm under the actual process. Record that observation and choose a tested hole correction; do not scale the entire assembly and unintentionally change its outside dimensions or center distances. Check whether slicer hole/XY compensation already applies.

For a worst-case fit, compare limits: `minimum_clearance = minimum_hole - maximum_shaft`; `maximum_clearance = maximum_hole - minimum_shaft`. Verify the range against the requested function. Do not assign arbitrary tolerances that the process cannot hold. Record measurement method and uncertainty where it matters.

## Essential digital checks

Query the actual modeled/exported hole sizes, center distances, wall/floor thicknesses, interface positions, thread dimensions and part-to-part interference, as applicable. Include measurement datums and coordinate axes. Mesh faceting can affect the inscribed diameter of a nominal circular hole: use a sufficiently fine tessellation and inspect the section rather than trusting smooth viewport shading.

Check dimensions before and after orientation/transform/export. An axis-aligned bounding box changes when a part is rotated; compare it to dimensions in the same frame. The STL script checks X/Y/Z in file coordinates without searching all rotations or applying scaling.

## Primary reference

[Prusa: Modeling with 3D printing in mind](https://help.prusa3d.com/article/modeling-with-3d-printing-in-mind_164135) explains process-dependent tolerances and the need for test prints. Consult actual manufacturer/profile data for the target process; there is no universal clearance or physical accuracy guarantee.
