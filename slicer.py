# Copyright (c) 2026 cris112212. MIT License — see LICENSE.
#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
3D Printing Slicer — Entry Point
=================================
Slices a 3D mesh (STL or PLY) into a layered toolpath and exports
KUKA robot arm motion code for additive manufacturing.

Developed during an internship at CDRSP (Centro para o Desenvolvimento
Rápido e Sustentado do Produto), Leiria, Portugal.

Usage
-----
    python slicer.py --file model.stl --layer-height 10 --width 20
    python slicer.py --file model.ply --layer-height 5  --width 15 --double-path

The script will:
  1. Load the 3D model (STL or PLY format)
  2. Slice it into horizontal layers at the given height interval
  3. Generate a continuous toolpath with optional double-pass infill
  4. Show a 3D preview of the path (requires Open3D)
  5. Export the path as KUKA KRL code (.src + .dat)
"""

import sys
import os
import argparse

# Add lib/ to path so imports work
sys.path.insert(0, os.path.join(os.path.dirname(__file__), "lib"))
import slicing as slc


def main():
    parser = argparse.ArgumentParser(
        description="Slice a 3D model and export KUKA robot code",
        formatter_class=argparse.ArgumentDefaultsHelpFormatter,
    )
    parser.add_argument("--file",         required=True,       help="Input STL or PLY file")
    parser.add_argument("--layer-height", type=float, default=10,  help="Layer height (mm)")
    parser.add_argument("--width",        type=float, default=20,  help="Extrusion width (mm)")
    parser.add_argument("--x-angle",      type=float, default=0.0, help="Tilt angle in X (degrees)")
    parser.add_argument("--y-angle",      type=float, default=0.0, help="Tilt angle in Y (degrees)")
    parser.add_argument("--double-path",  action="store_true",      help="Enable double-pass infill")
    parser.add_argument("--offset",       type=float, nargs=3,
                        default=[0.0, 0.0, 20.0], metavar=("X", "Y", "Z"),
                        help="Global position offset for KUKA base frame (mm)")
    parser.add_argument("--tool",         type=int, default=3,  help="KUKA tool data index")
    parser.add_argument("--base",         type=int, default=12, help="KUKA base data index")
    parser.add_argument("--no-preview",   action="store_true",   help="Skip 3D path preview")
    parser.add_argument("--no-export",    action="store_true",   help="Skip KUKA code export")
    args = parser.parse_args()

    print(f"\n3D Printing Slicer")
    print(f"  File:         {args.file}")
    print(f"  Layer height: {args.layer_height} mm")
    print(f"  Width:        {args.width} mm")
    print(f"  Double path:  {args.double_path}")
    print(f"  Offset:       {args.offset}\n")

    model = slc.slicer(
        filename=args.file,
        z_height=args.layer_height,
        offset=args.width,
        x_ang=args.x_angle,
        y_ang=args.y_angle,
        d_path=args.double_path,
    )

    print(f"\nSlicing complete.")
    print(f"  Layers:    {len(model.path)}")
    print(f"  Volume:    {model.volume:.2f} mm³")
    print(f"  Perimeter: {model.perimeter:.2f} mm")

    if not args.no_preview:
        print("\nLaunching 3D path preview (close window to continue)...")
        model.viewPath()

    if not args.no_export:
        print("\nExporting KUKA program...")
        model.exportPath2Kuka(args.offset, args.tool, args.base)


if __name__ == "__main__":
    main()