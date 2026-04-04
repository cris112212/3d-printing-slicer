# 3D Printing Slicer for KUKA Robots

A custom 3D mesh slicer for additive manufacturing with industrial robot arms, developed during an internship at **CDRSP** (Centro para o Desenvolvimento Rápido e Sustentado do Produto), Leiria, Portugal.

The slicer takes a 3D model (STL or PLY), slices it into horizontal layers, generates a continuous print path with optional double-pass infill, and exports ready-to-run **KUKA KRL** robot code.

---

## Features

- **STL and PLY support** — reads both ASCII and binary formats
- **Tilted plane slicing** — supports slicing at arbitrary X/Y angles (not just horizontal)
- **Polygon offsetting** — automatically offsets contours by half the extrusion width, so printed edges align with the model boundary
- **Path seam selection** — interactive selection of where each layer's seam (start/end join) is placed, with 3D preview
- **Double-pass infill** — optional inner contour pass for denser prints
- **KUKA KRL export** — generates `.src` + `.dat` program files for direct execution on KUKA robot arms
- **3D path visualization** — interactive Open3D viewer, color-coded by layer

---

## Architecture

```
3d-printing-slicer/
├── slicer.py            CLI entry point
└── lib/
    ├── slicing.py       Core Slicer class — orchestrates the full pipeline
    ├── slicingmath.py   Computational geometry primitives (intersections, offsets, projections)
    ├── pathing.py       Contour ordering, seam placement, path stitching
    ├── model.py         PLY and STL mesh loaders (ASCII + binary)
    ├── kuka.py          KUKA KRL code generator (.src + .dat)
    └── visualization.py 3D path and seam viewer (Open3D)
```

---

## Pipeline

```
STL/PLY file
     │
     ▼
  model.py ─── parse vertices & faces (ASCII or binary)
     │
     ▼
 slicing.py ── center mesh, compute bounding box, number of layers
     │
     ├─── for each layer:
     │      slicingmath.py ── intersect faces with slicing plane
     │      slicingmath.py ── order intersection segments into closed contour
     │      slicingmath.py ── offset contour by extrusion width / 2
     │
     ▼
 pathing.py ─── select seam point (interactive), apply consistently across layers
     │
     ▼
  kuka.py ──── write .src (LIN movement commands) + .dat (declarations)
     │
     ▼
visualization.py ── Open3D 3D viewer
```

---

## Getting Started

```bash
# Clone
git clone https://github.com/cris112212/3d-printing-slicer.git
cd 3d-printing-slicer

# Install dependencies
pip install -r requirements.txt

# Run on an STL file
python slicer.py --file model.stl --layer-height 10 --width 20

# With double-pass infill and custom KUKA offset
python slicer.py --file model.stl --layer-height 5 --width 15 \
    --double-path \
    --offset 0.0 0.0 20.0 \
    --tool 3 --base 12

# Skip preview (headless / CI)
python slicer.py --file model.stl --layer-height 10 --width 20 --no-preview
```

### Options

| Flag | Default | Description |
|------|---------|-------------|
| `--file` | required | Input STL or PLY model |
| `--layer-height` | 10 | Layer thickness in mm |
| `--width` | 20 | Extrusion width in mm |
| `--x-angle` | 0 | Slicing plane tilt in X (degrees) |
| `--y-angle` | 0 | Slicing plane tilt in Y (degrees) |
| `--double-path` | off | Enable inner contour pass |
| `--offset X Y Z` | 0 0 20 | Global offset for KUKA base frame |
| `--tool` | 3 | KUKA TOOL_DATA index |
| `--base` | 12 | KUKA BASE_DATA index |
| `--no-preview` | off | Skip Open3D visualization |
| `--no-export` | off | Skip KUKA code generation |

---

## Output

Running the slicer produces:

- **`model.src`** — KUKA KRL motion program with `LIN` commands for each layer point
- **`model.dat`** — companion declarations file required by the KUKA controller
- Interactive 3D path preview (layered, color-coded by layer transition)

---

## Key Algorithms

### Plane-Triangle Intersection
For each triangular face, checks all three edges (AB, AC, CB) for intersection with the slicing plane using parametric line-plane intersection. Degenerate cases (edge lies in plane, face tangent to plane) are handled explicitly.

### Contour Ordering
Intersection segments are stored as unordered pairs. A greedy point-matching algorithm (`fastPoint2Close`) chains them into a closed polygon by finding which segment endpoint connects to the last added point.

### Polygon Offsetting
Uses [Shapely's](https://shapely.readthedocs.io/) `LinearRing.parallel_offset()` to inset/outset the contour by half the extrusion width. Clockwise orientation is detected and used to choose the correct offset direction.

### Seam Placement
The start/end seam is placed interactively: the user picks a distance along the first layer's perimeter. A perpendicular line through that point is then used to find the seam location on all subsequent layers consistently.

---

## Tech Stack

- **Python 3.9+**
- **NumPy** — array math and mesh operations
- **Shapely** — polygon offsetting
- **Open3D** — 3D visualization
- **struct** — binary STL/PLY parsing

---

## Context

Developed as part of a 3rd-year internship in the Applied Mathematics degree (LMATE) at CDRSP, a research center focused on rapid and sustainable product development, specializing in additive manufacturing and bioprinting technologies.