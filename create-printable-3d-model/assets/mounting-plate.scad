// Millimetres. Example only; adapt the dimensions and process before printing.
// Local CAD source, not a generated STL or a physically calibrated part.
length_mm = 40;
width_mm = 20;
thickness_mm = 3;
hole_pitch_mm = 24;
screw_nominal_d_mm = 4;
hole_diametral_clearance_mm = 0.4; // total diameter increase, NOT per-side gap
hole_d_mm = screw_nominal_d_mm + hole_diametral_clearance_mm;
min_edge_ligament_mm = 2; // example constraint, not a universal strength rule
$fa = 3;
$fs = 0.15;

assert(length_mm > 0 && width_mm > 0 && thickness_mm > 0);
assert(hole_pitch_mm > 0 && hole_d_mm > 0);
assert((length_mm-hole_pitch_mm-hole_d_mm)/2 >= min_edge_ligament_mm,
       "Insufficient material from hole edge to plate end");
assert((width_mm-hole_d_mm)/2 >= min_edge_ligament_mm,
       "Insufficient material from hole edge to plate side");
assert(hole_pitch_mm > hole_d_mm, "Holes intersect");

difference() {
    cube([length_mm, width_mm, thickness_mm]);
    for (x = [(length_mm-hole_pitch_mm)/2, (length_mm+hole_pitch_mm)/2])
        translate([x, width_mm/2, -0.1])
            cylinder(h=thickness_mm+0.2, d=hole_d_mm);
}
