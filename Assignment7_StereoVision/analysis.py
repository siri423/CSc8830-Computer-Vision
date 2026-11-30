"""Core calculations for the Assignment 7 calibrated stereo and room demo."""

from __future__ import annotations

import json
from pathlib import Path

import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont


HERE = Path(__file__).resolve().parent
ETH = HERE / "data" / "public" / "ETH3D" / "two_view_training" / "delivery_area_1s"
REDWOOD = HERE / "data" / "public" / "Redwood_Bedroom"


def read_pfm(path: Path) -> np.ndarray:
    """Read a Middlebury PFM disparity image, including endian and row order."""
    with path.open("rb") as stream:
        magic = stream.readline().decode("ascii").strip()
        if magic not in {"PF", "Pf"}:
            raise ValueError(f"Unsupported PFM header: {magic}")
        width, height = map(int, stream.readline().split())
        scale = float(stream.readline().strip())
        dtype = "<f4" if scale < 0 else ">f4"
        data = np.frombuffer(stream.read(), dtype=dtype)
    channels = 3 if magic == "PF" else 1
    expected = width * height * channels
    if data.size != expected:
        raise ValueError("PFM pixel count does not match its header")
    shape = (height, width, channels) if channels == 3 else (height, width)
    return np.flipud(data.reshape(shape).copy())


def load_stereo_sample() -> dict:
    left = cv2.imread(str(ETH / "im0.png"), cv2.IMREAD_GRAYSCALE)
    right = cv2.imread(str(ETH / "im1.png"), cv2.IMREAD_GRAYSCALE)
    if left is None or right is None:
        raise FileNotFoundError("ETH3D stereo images are missing from the data folder")
    return {
        "left": left,
        "right": right,
        "ground_truth": read_pfm(ETH / "disp0GT.pfm"),
        "mask": cv2.imread(str(ETH / "mask0nocc.png"), cv2.IMREAD_GRAYSCALE) > 0,
        "fx": 711.415,
        "fy": 711.415,
        "cx": 376.739,
        "cy": 222.302,
        "baseline_mm": 59.9701,
    }


def compute_disparity(left: np.ndarray, right: np.ndarray) -> np.ndarray:
    """Compute dense disparity with OpenCV StereoSGBM."""
    matcher = cv2.StereoSGBM_create(
        minDisparity=0,
        numDisparities=64,
        blockSize=7,
        P1=8 * 7 * 7,
        P2=32 * 7 * 7,
        disp12MaxDiff=1,
        uniquenessRatio=8,
        speckleWindowSize=100,
        speckleRange=2,
        preFilterCap=31,
        mode=cv2.STEREO_SGBM_MODE_SGBM_3WAY,
    )
    return matcher.compute(left, right).astype(np.float32) / 16.0


def disparity_metrics(estimate: np.ndarray, reference: np.ndarray, mask: np.ndarray) -> dict:
    """Compare valid SGBM estimates to the benchmark's reference disparity."""
    valid_ref = mask & np.isfinite(reference) & (reference > 0)
    valid_est = valid_ref & np.isfinite(estimate) & (estimate > 0)
    if not np.any(valid_est):
        raise ValueError("Stereo matcher returned no valid pixels")
    error = np.abs(estimate[valid_est] - reference[valid_est])
    return {
        "reference_pixels": int(valid_ref.sum()),
        "estimated_pixels": int(valid_est.sum()),
        "coverage": float(valid_est.sum() / valid_ref.sum()),
        "mae_px": float(error.mean()),
        "median_error_px": float(np.median(error)),
        "p90_error_px": float(np.percentile(error, 90)),
    }


def _sample_disparity(disparity: np.ndarray, x: int, y: int, radius: int = 5) -> tuple[float, int]:
    h, w = disparity.shape
    if not (0 <= x < w and 0 <= y < h):
        raise ValueError("Selected image coordinate is outside the image")
    for r in (radius, 10, 18):
        crop = disparity[max(0, y-r):min(h, y+r+1), max(0, x-r):min(w, x+r+1)]
        vals = crop[np.isfinite(crop) & (crop > 0)]
        if vals.size:
            return float(np.median(vals)), int(vals.size)
    raise ValueError(f"No valid disparity near pixel ({x}, {y}); choose a textured point")


def unproject_stereo_point(sample: dict, disparity: np.ndarray, x: int, y: int) -> dict:
    d, support = _sample_disparity(disparity, int(x), int(y))
    z = sample["fx"] * sample["baseline_mm"] / d
    return {
        "pixel": (int(x), int(y)),
        "disparity_px": d,
        "support_pixels": support,
        "X_mm": (x - sample["cx"]) * z / sample["fx"],
        "Y_mm": (y - sample["cy"]) * z / sample["fy"],
        "Z_mm": z,
    }


def measure_stereo_rectangle(sample: dict, disparity: np.ndarray, corners: list[tuple[int, int]]) -> dict:
    """Triangulate four user-marked image corners and measure their 3D edges."""
    if len(corners) != 4:
        raise ValueError("Provide four corners: top-left, top-right, bottom-left, bottom-right")
    points = [unproject_stereo_point(sample, disparity, x, y) for x, y in corners]
    xyz = [np.array([p["X_mm"], p["Y_mm"], p["Z_mm"]]) for p in points]
    width_top = float(np.linalg.norm(xyz[1] - xyz[0]))
    width_bottom = float(np.linalg.norm(xyz[3] - xyz[2]))
    height_left = float(np.linalg.norm(xyz[2] - xyz[0]))
    height_right = float(np.linalg.norm(xyz[3] - xyz[1]))
    return {
        "points": points,
        "width_top_mm": width_top,
        "width_bottom_mm": width_bottom,
        "height_left_mm": height_left,
        "height_right_mm": height_right,
        "width_mm": float(np.mean([width_top, width_bottom])),
        "height_mm": float(np.mean([height_left, height_right])),
        "mean_depth_mm": float(np.mean([p["Z_mm"] for p in points])),
    }


def load_room_frames() -> list[dict]:
    """Load the compact, timestamp-ordered Redwood bedroom RGB-D sample."""
    manifest = json.loads((REDWOOD / "trajectory_sample.json").read_text())
    records = []
    for item in manifest["frames"]:
        rgb_path = REDWOOD / item["rgb"]
        depth_path = REDWOOD / item["depth"]
        color = cv2.imread(str(rgb_path), cv2.IMREAD_COLOR)
        depth = cv2.imread(str(depth_path), cv2.IMREAD_UNCHANGED)
        if color is None or depth is None:
            continue
        records.append({
            "frame": int(item["frame"]),
            "color": cv2.cvtColor(color, cv2.COLOR_BGR2RGB),
            "depth_m": depth.astype(np.float32) / 1000.0,
            "pose": np.asarray(item["pose"], dtype=np.float64),
        })
    if len(records) < 10:
        raise FileNotFoundError("The compact Redwood RGB-D sample is incomplete")
    return records


def reconstruct_room(records: list[dict], pixel_stride: int = 6) -> tuple[np.ndarray, dict]:
    """Fuse sampled RGB-D pixels with the provided camera-to-world trajectory."""
    fx = fy = 262.5
    cx, cy = 159.75, 119.75
    points = []
    for record in records:
        depth = record["depth_m"]
        height, width = depth.shape
        ys, xs = np.mgrid[0:height:pixel_stride, 0:width:pixel_stride]
        z = depth[::pixel_stride, ::pixel_stride]
        good = np.isfinite(z) & (z >= 0.35) & (z <= 6.0)
        x = (xs - cx) * z / fx
        y = (ys - cy) * z / fy
        camera = np.stack([x[good], y[good], z[good], np.ones(int(good.sum()))], axis=1)
        # Redwood's Open3D trajectory stores camera-to-world poses.
        world = camera @ record["pose"].T
        points.append(world[:, :3])
    cloud = np.concatenate(points, axis=0)
    # The Redwood trajectory coordinate convention has Y as the vertical axis.
    lower, upper = np.percentile(cloud, [5, 95], axis=0)
    extent = upper - lower
    dimensions = {
        "length_m": float(extent[0]),
        "height_m": float(extent[1]),
        "width_m": float(extent[2]),
        "area_m2": float(extent[0] * extent[2]),
        "reference_area_m2": 21.01,
        "area_error_percent": float(abs(extent[0] * extent[2] - 21.01) / 21.01 * 100),
        "point_count": int(len(cloud)),
        "frame_count": int(len(records)),
        "percentile_bounds": [lower.tolist(), upper.tolist()],
    }
    return cloud, dimensions


def make_disparity_preview(disparity: np.ndarray) -> np.ndarray:
    valid = np.isfinite(disparity) & (disparity > 0)
    preview = np.zeros(disparity.shape, dtype=np.uint8)
    if valid.any():
        lo, hi = np.percentile(disparity[valid], [2, 98])
        preview[valid] = np.clip((disparity[valid] - lo) * 255.0 / max(hi - lo, 1e-6), 0, 255).astype(np.uint8)
    return cv2.applyColorMap(preview, cv2.COLORMAP_TURBO)


def make_room_plot(cloud: np.ndarray, width: int = 900, height: int = 600) -> np.ndarray:
    """Draw a top-down point-cloud plot without a plotting-library dependency."""
    low, high = np.percentile(cloud[:, [0, 2]], [5, 95], axis=0)
    x0, z0 = low
    x1, z1 = high
    xpad = max((x1 - x0) * 0.06, 0.1)
    zpad = max((z1 - z0) * 0.06, 0.1)
    x0, x1, z0, z1 = x0 - xpad, x1 + xpad, z0 - zpad, z1 + zpad
    margin_left, margin_right, margin_top, margin_bottom = 75, 35, 45, 70
    plot_w = width - margin_left - margin_right
    plot_h = height - margin_top - margin_bottom
    image = Image.new("RGB", (width, height), "white")
    draw = ImageDraw.Draw(image)
    font = ImageFont.load_default()

    def point(px, pz):
        u = margin_left + (px - x0) / (x1 - x0) * plot_w
        v = margin_top + (1.0 - (pz - z0) / (z1 - z0)) * plot_h
        return int(u), int(v)

    for px, pz in cloud[::10, [0, 2]]:
        u, v = point(float(px), float(pz))
        if margin_left <= u < width - margin_right and margin_top <= v < height - margin_bottom:
            draw.point((u, v), fill=(23, 107, 135))

    left_top = point(float(low[0]), float(high[1]))
    right_bottom = point(float(high[0]), float(low[1]))
    draw.rectangle([left_top, right_bottom], outline=(208, 90, 53), width=3)
    draw.rectangle([margin_left, margin_top, width - margin_right, height - margin_bottom], outline=(150, 160, 165), width=1)
    draw.text((margin_left, 12), "Top-down fused room points; outlined box is the 5th-to-95th percentile envelope", fill=(29, 41, 57), font=font)
    draw.text((width // 2 - 32, height - 25), "Room X (m)", fill=(29, 41, 57), font=font)
    draw.text((8, height // 2), "Room Z (m)", fill=(29, 41, 57), font=font)
    draw.text((margin_left, height - margin_bottom + 10), f"{low[0]:.1f}", fill=(92, 103, 112), font=font)
    draw.text((width - margin_right - 28, height - margin_bottom + 10), f"{high[0]:.1f}", fill=(92, 103, 112), font=font)
    return np.asarray(image)
