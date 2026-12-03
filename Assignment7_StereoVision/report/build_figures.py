"""Create report graphics using the same calculations as the Streamlit app."""

from pathlib import Path
import sys

import cv2
from PIL import Image, ImageDraw, ImageFont
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from analysis import compute_disparity, load_room_frames, load_stereo_sample, make_disparity_preview, make_room_plot, reconstruct_room

OUT = Path(__file__).resolve().parent / "figures"
OUT.mkdir(exist_ok=True)

sample = load_stereo_sample()
disp = compute_disparity(sample["left"], sample["right"])
font = ImageFont.load_default()
panel_w, panel_h, title_h = 360, 240, 34
canvas = Image.new("RGB", (panel_w * 3, panel_h + title_h), "white")
draw = ImageDraw.Draw(canvas)
draw.text((10, 8), "ETH3D stereo pair and computed disparity", fill="#1D2939", font=font)
images = [
    Image.fromarray(sample["left"]).convert("RGB"),
    Image.fromarray(sample["right"]).convert("RGB"),
    Image.fromarray(cv2.cvtColor(make_disparity_preview(disp), cv2.COLOR_BGR2RGB)),
]
marked = images[0].copy()
mark = ImageDraw.Draw(marked)
corners = [(303, 257), (611, 236), (608, 350), (302, 403)]
mark.line(corners + [corners[0]], fill=(255, 90, 50), width=3)
for x, y in corners:
    mark.ellipse((x-4, y-4, x+4, y+4), fill=(255, 210, 30))
images[0] = marked
for index, (label, image) in enumerate(zip(["Left view", "Right view", "SGBM disparity"], images)):
    image.thumbnail((panel_w - 12, panel_h - 12))
    x = index * panel_w + (panel_w - image.width) // 2
    y = title_h + 2
    canvas.paste(image, (x, y))
    draw.text((index * panel_w + 10, panel_h + 14), label, fill="#087E8B", font=font)
canvas.save(OUT / "stereo_sample.png")

records = load_room_frames()
cloud, room = reconstruct_room(records)
room_plot = Image.fromarray(make_room_plot(cloud, width=900, height=600))
draw = ImageDraw.Draw(room_plot)
draw.text((12, 34), f"Bedroom sample: {room['frame_count']} keyframes, estimated {room['area_m2']:.2f} m2", fill="#087E8B", font=font)
room_plot.save(OUT / "room_envelope.png")
print("Created report figures")
