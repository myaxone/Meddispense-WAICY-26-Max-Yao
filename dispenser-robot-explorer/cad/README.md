# CAD source: MAX_v4 (SolidWorks)

`MAX_v4.zip` is the builder's SolidWorks export (assembly `servomech.SLDASM` + parts). Nothing here needs SolidWorks:
the numbers are decoded straight from the files.

- `tools/sw_sections.py`, `tools/sw_mesh.py`: read the compressed sections of a `.SLDPRT` and turn its display lists into triangles
  (vertex array preceded by a triangle-strip length table, followed by normals; strips verified 100 % against the normals).
- `tools/export_meshes.py` → `meshes/<part>.npy` (triangles, mm, part frame) + `meshes/info.json` (extents).
- `tools/sw_comps2.py` → `servomech_components_raw.json`, `assem2_components_raw.json`: component name + 3×3 rotation + translation
  from the assembly's `Contents/Config-0` (world = p·R + t, mm, Y up).
- `make_instances.py` → `instances.json`: curated placements. A few transforms were unreadable and are filled from the
  six-fold symmetry (`"filled": true`): servobase, one tall column, one leg (0°), hopper 6, one laser gate, and lids on
  five hoppers (the CAD places one). There are five legs; −120° is left open for the screen.
- `anatomy_parts.py` → `../anatomy/cad_parts.json` (plates, lathe profiles, funnel rings, plan hulls for the SVG figure).
- `bboxes.py` → `bboxes.json`: world bounding boxes per instance (base underside at y = 0).

Key numbers (mm, base underside = 0): decks Ø260 at 0 / 134 / 168 / 285; legs 130, short columns 30, tall columns 113.4;
stations on R 85 at 30° + 60k; servos on R 75; revolver drum Ø54 × 31 at 192–223; hoppers Ø82 × 78 at 216–294; lids to 320;
funnel Ø220 → Ø20 spout at (82, −47.5); pill box 48 × 40 × 40 centred R 100 at −30°; 7" 1024×600 screen at −120°, tilted 5°.

Not placed in the assembly: the 220 mm fence ring (围栏), a second LM2596, magnets, pills, `1.SLDPRT`, `药仓2`.
