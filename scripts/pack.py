"""Packs rendered frames into an animated WebP: python scripts/pack.py FRAMES_DIR OUT.webp QUALITY

Every frame is stored whole (kmax=1): changes-only frames leave ghosts of the last scene in the dark areas.
"""
import sys
from pathlib import Path

from PIL import Image

files = sorted(Path(sys.argv[1]).glob("0*.png"))
frames = (Image.open(f).resize((960, 480), Image.Resampling.BOX) for f in files)
next(frames).save(sys.argv[2], save_all=True, append_images=frames, duration=50, loop=0, quality=int(sys.argv[3]), method=4, kmin=0, kmax=1)
