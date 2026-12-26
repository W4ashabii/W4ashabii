"""Packs rendered frames into an animated WebP: python scripts/pack.py FRAMES_DIR OUT.webp QUALITY WIDTH KMIN KMAX

The banner uses: 30 880 9 40
"""
import sys
from pathlib import Path

from PIL import Image

files = sorted(Path(sys.argv[1]).glob("0*.png"))
frames = (Image.open(f).resize((int(sys.argv[4]) if len(sys.argv) > 4 else 960, (int(sys.argv[4]) if len(sys.argv) > 4 else 960) // 2), Image.Resampling.BOX) for f in files)
next(frames).save(sys.argv[2], save_all=True, append_images=frames, duration=50, loop=0, quality=int(sys.argv[3]), method=4, kmin=int(sys.argv[5]) if len(sys.argv) > 5 else 0, kmax=int(sys.argv[6]) if len(sys.argv) > 6 else 1)
