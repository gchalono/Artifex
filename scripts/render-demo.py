"""Render an actual offline-eval terminal transcript as a compact replay GIF.

Optional presentation tool: needs Pillow and a monospace font, no model calls.
Usage: python scripts/render-demo.py transcript.txt docs/assets/offline-replay.gif
"""
from pathlib import Path
import sys
from PIL import Image, ImageDraw, ImageFont

lines = Path(sys.argv[1]).read_text().splitlines()
if not lines or lines[0] != "ARTIFEX / OFFLINE EVALUATION":
    raise ValueError("Expected a transcript captured from offline-eval.mjs")
font = ImageFont.truetype("DejaVuSansMono.ttf", 16)
head = ImageFont.truetype("DejaVuSansMono.ttf", 19)
small = ImageFont.truetype("DejaVuSansMono.ttf", 13)
frames, delays = [], []
for k in range(2, len(lines)+1):
    if not lines[k-1].strip():
        continue
    im = Image.new("RGB", (1000, 550), "#0d1420")
    d = ImageDraw.Draw(im)
    d.rounded_rectangle((12, 12, 988, 538), radius=15, fill="#141e2b", outline="#344557", width=2)
    for i, c in enumerate(("#ed756b", "#e7bd6a", "#6abc91")):
        d.ellipse((32 + i*19, 28, 44 + i*19, 40), fill=c)
    d.text((100, 25), "artifex / observed offline replay", font=head, fill="#e1e9f2")
    d.line((30, 56, 970, 56), fill="#344557")
    for j, line in enumerate(lines[:k]):
        if len(line)>95:
            raise ValueError("Transcript line exceeds renderer width")
        color = "#7dd3ac" if line.startswith("PASS") or line.startswith("3/3") else "#e8c17b" if line.startswith("> ") or line.startswith("Controller test gates") else "#cbd7e4"
        d.text((32, 72+j*21), line, fill=color, font=font)
    d.text((32, 510), "SCRIPTED MODEL  /  REAL LOCAL EXECUTION  /  TIME COMPRESSED", font=small, fill="#92a5b9")
    frames.append(im.quantize(colors=64))
    delays.append(4200 if k==len(lines) else 1050)
frames[0].save(sys.argv[2], save_all=True, append_images=frames[1:], duration=delays, loop=0, optimize=True, disposal=1)
