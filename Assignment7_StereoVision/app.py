"""Streamlit demonstration for CSc 8830 Assignment 7."""

from __future__ import annotations

import cv2
import numpy as np
import streamlit as st
from pathlib import Path

from analysis import (
    compute_disparity,
    disparity_metrics,
    load_room_frames,
    load_stereo_sample,
    make_room_plot,
    make_disparity_preview,
    measure_stereo_rectangle,
    reconstruct_room,
)


st.set_page_config(page_title="Assignment 7 | Stereo and Room Sizing", layout="wide")


@st.cache_data(show_spinner="Computing calibrated stereo disparity...")
def stereo_results():
    sample = load_stereo_sample()
    disparity = compute_disparity(sample["left"], sample["right"])
    metrics = disparity_metrics(disparity, sample["ground_truth"], sample["mask"])
    return sample, disparity, metrics


@st.cache_data(show_spinner="Reconstructing the room from sampled RGB-D frames...")
def room_results():
    records = load_room_frames()
    cloud, dimensions = reconstruct_room(records)
    return records, cloud, dimensions


def show_stereo():
    st.header("Part 1: Calibrated stereo object sizing")
    st.write(
        "This demo uses a real left and right image pair. The app computes disparity, "
        "uses the known camera calibration to estimate depth, and triangulates marked points."
    )
    sample, disparity, metrics = stereo_results()
    pair_left, pair_right = st.columns(2)
    pair_left.image(sample["left"], caption="Left camera image", use_container_width=True, clamp=True)
    pair_right.image(sample["right"], caption="Right camera image", use_container_width=True, clamp=True)
    st.caption(
        f"ETH3D delivery-area scene. Image size {sample['left'].shape[1]} × "
        f"{sample['left'].shape[0]} pixels; focal length {sample['fx']:.3f} px; "
        f"baseline {sample['baseline_mm']:.4f} mm."
    )

    preview = make_disparity_preview(disparity)
    st.image(preview, channels="BGR", caption="Computed disparity: warmer colors indicate larger disparity and closer points", use_container_width=True)
    cols = st.columns(3)
    cols[0].metric("Reference pixels evaluated", f"{metrics['reference_pixels']:,}")
    cols[1].metric("Valid disparity coverage", f"{metrics['coverage'] * 100:.1f}%")
    cols[2].metric("Mean absolute disparity error", f"{metrics['mae_px']:.3f} px")
    with st.expander("What the validation numbers mean"):
        st.write(
            f"The SGBM disparity estimate is compared with ETH3D's reference disparity. "
            f"The median absolute error is {metrics['median_error_px']:.3f} pixels and the "
            f"90th-percentile error is {metrics['p90_error_px']:.3f} pixels. These validate "
            "disparity, not the physical dimensions of the wooden crate."
        )

    st.subheader("Estimate the visible upper front panel")
    st.write("Enter approximate image coordinates for the four face corners. The coordinates are in pixels, with (0, 0) at the upper left.")
    defaults = [(303, 257), (611, 236), (302, 403), (608, 350)]
    labels = ["Top-left", "Top-right", "Bottom-left", "Bottom-right"]
    coordinate_cols = st.columns(4)
    corners = []
    for col, label, (dx, dy) in zip(coordinate_cols, labels, defaults):
        with col:
            st.markdown(f"**{label}**")
            x = st.number_input(f"x, {label.lower()}", 0, sample["left"].shape[1] - 1, dx, key=f"stereo_x_{label}")
            y = st.number_input(f"y, {label.lower()}", 0, sample["left"].shape[0] - 1, dy, key=f"stereo_y_{label}")
            corners.append((int(x), int(y)))
    marked = cv2.cvtColor(sample["left"].copy(), cv2.COLOR_GRAY2RGB)
    polygon = np.array([corners[0], corners[1], corners[3], corners[2]], dtype=np.int32)
    cv2.polylines(marked, [polygon], isClosed=True, color=(255, 90, 50), thickness=2)
    for label, (x, y) in zip(labels, corners):
        cv2.circle(marked, (x, y), 5, (255, 210, 30), -1)
        cv2.putText(marked, label, (x + 5, max(14, y - 6)), cv2.FONT_HERSHEY_SIMPLEX, 0.38, (255, 255, 255), 1, cv2.LINE_AA)
    st.image(marked, caption="Selected points used for triangulation", use_container_width=True)
    try:
        dimensions = measure_stereo_rectangle(sample, disparity, corners)
        out = st.columns(4)
        out[0].metric("Estimated face width", f"{dimensions['width_mm'] / 1000:.2f} m")
        out[1].metric("Estimated face height", f"{dimensions['height_mm'] / 1000:.2f} m")
        out[2].metric("Average point depth", f"{dimensions['mean_depth_mm'] / 1000:.2f} m")
        out[3].metric("Mean corner support", f"{np.mean([p['support_pixels'] for p in dimensions['points']]):.0f} px")
        st.caption(
            "This is an approximate size from the four selected points and their local median disparities. "
            "It is sensitive to point placement, occlusion, and whether all four points lie on the same face."
        )
        with st.expander("Triangulated corner coordinates and edge lengths"):
            st.dataframe([
                {"corner": name, **point}
                for name, point in zip(labels, dimensions["points"])
            ], use_container_width=True, hide_index=True)
            st.write(
                f"Top/bottom widths: {dimensions['width_top_mm']:.1f} mm and "
                f"{dimensions['width_bottom_mm']:.1f} mm. Left/right heights: "
                f"{dimensions['height_left_mm']:.1f} mm and {dimensions['height_right_mm']:.1f} mm."
            )
    except ValueError as exc:
        st.warning(str(exc))


def _estimate_fundamental(left: np.ndarray, right: np.ndarray):
    detector = cv2.SIFT_create(nfeatures=1800)
    kp1, desc1 = detector.detectAndCompute(left, None)
    kp2, desc2 = detector.detectAndCompute(right, None)
    if desc1 is None or desc2 is None:
        raise ValueError("Not enough image texture to find matching features")
    pairs = cv2.BFMatcher(cv2.NORM_L2).knnMatch(desc1, desc2, k=2)
    good = [a for a, b in pairs if a.distance < 0.75 * b.distance]
    if len(good) < 8:
        raise ValueError("At least eight reliable point matches are needed")
    p1 = np.float32([kp1[m.queryIdx].pt for m in good])
    p2 = np.float32([kp2[m.trainIdx].pt for m in good])
    matrix, mask = cv2.findFundamentalMat(p1, p2, cv2.FM_RANSAC, 1.0, 0.999)
    if matrix is None or mask is None:
        raise ValueError("The fundamental matrix could not be estimated")
    return matrix, int(mask.sum()), len(good)


def show_uncalibrated():
    st.header("Part 2: Uncalibrated stereo derivation")
    st.write(
        "The images can be used to estimate a fundamental matrix from point correspondences without entering camera intrinsics or baseline. "
        "That matrix constrains matching points to epipolar lines."
    )
    sample, _, _ = stereo_results()
    try:
        matrix, inliers, total = _estimate_fundamental(sample["left"], sample["right"])
        st.dataframe(matrix, use_container_width=True)
        c1, c2 = st.columns(2)
        c1.metric("SIFT matches after ratio check", total)
        c2.metric("RANSAC inliers", inliers)
        st.caption("This is an automatically estimated matrix for demonstrating the correspondence step; your handwritten page should show the derivation and chosen point pairs.")
    except ValueError as exc:
        st.warning(str(exc))
    st.info(
        "A fundamental matrix alone gives projective geometry, not a unique real-world length. "
        "To report metric object dimensions, the derivation must state the extra metric-upgrade constraints and scale reference used. "
        "The worked guide explains this limitation instead of inventing a physical scale."
    )
    st.markdown("**Derivation stages**")
    st.markdown(
        "1. Detect and match image points.\n"
        "2. Use at least eight non-degenerate matches to form the epipolar equations.\n"
        "3. Solve for the rank-two fundamental matrix and check epipolar residuals.\n"
        "4. Rectify the pair and form a projective reconstruction.\n"
        "5. Upgrade to metric geometry, then set physical scale before measuring reconstructed edges."
    )


def show_room():
    st.header("Part 3: Room dimensions from RGB-D video frames")
    st.write(
        "This example uses a public residential-bedroom RGB-D sequence. Each sampled frame has a synchronized depth image, "
        "camera calibration, and a camera pose from the dataset. The app unprojects depth pixels into 3D and combines the frames."
    )
    records, cloud, room = room_results()
    video_path = Path(__file__).resolve().parent / "data" / "public" / "Redwood_Bedroom" / "bedroom_sample_preview.mp4"
    st.video(video_path.read_bytes())
    st.caption("Accelerated preview: 100 color frames sampled every 200 frames from the original 30 fps sequence. Depth and pose data are used for the measurement below.")
    current = st.select_slider("Browse sampled video frame", options=list(range(len(records))), value=0, format_func=lambda i: f"Frame {records[i]['frame']}")
    selected = records[current]
    image_col, depth_col = st.columns(2)
    image_col.image(selected["color"], caption=f"Bedroom RGB frame {selected['frame']}", use_container_width=True)
    depth_vis = np.clip(selected["depth_m"] / 6.0 * 255, 0, 255).astype(np.uint8)
    depth_vis[selected["depth_m"] <= 0] = 0
    depth_col.image(cv2.applyColorMap(depth_vis, cv2.COLORMAP_TURBO), channels="BGR", caption="Registered depth (colorized for display)", use_container_width=True)

    a, b, c = st.columns(3)
    a.metric("Estimated room length", f"{room['length_m']:.2f} m")
    b.metric("Estimated room width", f"{room['width_m']:.2f} m")
    c.metric("Estimated height", f"{room['height_m']:.2f} m")
    a, b, c = st.columns(3)
    a.metric("Estimated floor area", f"{room['area_m2']:.2f} m²")
    b.metric("Published room area", f"{room['reference_area_m2']:.2f} m²")
    c.metric("Area difference", f"{room['area_error_percent']:.1f}%")

    st.image(make_room_plot(cloud), caption="Top-down view of fused RGB-D points", use_container_width=True)
    st.caption(
        f"The estimate fuses {room['point_count']:,} sampled depth points from {room['frame_count']} keyframes. "
        "The 5th-to-95th percentile envelope reduces extreme coordinate values; it does not identify walls or remove furniture explicitly. "
        "The reported reference area is from the dataset, not from this app."
    )
    st.warning(
        "This is a benchmark demonstration, not a measurement of your home. The dataset provides the RGB-D sequence and camera poses; "
        "it does not demonstrate camera-pose estimation from plain phone video."
    )


st.title("CSc 8830 | Assignment 7")
st.caption("Calibrated stereo, uncalibrated stereo, and room sizing")
tabs = st.tabs(["Overview", "Part 1: Stereo size", "Part 2: Derivation", "Part 3: Room size"])
with tabs[0]:
    st.subheader("Three computer-vision tasks, one place")
    st.markdown(
        "- **Calibrated stereo:** estimate disparity, depth, and the 3D dimensions of a marked object face.\n"
        "- **Uncalibrated stereo:** estimate epipolar geometry and explain what additional information is needed for metric size.\n"
        "- **Room sizing:** fuse registered depth from sampled bedroom video frames using the supplied camera trajectory."
    )
    st.info("All examples use cited public benchmark data. The included room is a benchmark bedroom, not the student's home.")
    st.markdown("**Data sources:** ETH3D stereo benchmark and the Redwood Indoor LiDAR-RGBD dataset. See the project README for dataset citations and license notes.")
with tabs[1]:
    show_stereo()
with tabs[2]:
    show_uncalibrated()
with tabs[3]:
    show_room()

st.divider()
st.caption("CSc 8830 Computer Vision | Assignment 7 | Reproducible public-data demonstration")
