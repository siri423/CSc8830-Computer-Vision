<!-- Supplementary text summary. The final report is built from Assignment7_Report_Body.tex and Part2_Handwritten.pdf using build_final_report.py. -->

# CSc 8830 Computer Vision: Assignment 7

**Stereo object sizing, uncalibrated stereo, and room dimensions from RGB-D video**  

**Repository:** https://github.com/siri423/CSc8830-Computer-Vision/tree/main/Assignment7_StereoVision

**Live demonstration:** https://csc8830-assignment7-stereo.streamlit.app/

## Summary

This project implements a calibrated-stereo object-sizing demonstration, an uncalibrated fundamental-matrix analysis, and a room-envelope estimator. It uses two cited public datasets: ETH3D for calibrated stereo and Redwood for a residential bedroom RGB-D sequence. The room is a benchmark scene, not the student's home.

## Part 1: calibrated stereo object size

### Method

The ETH3D sample provides a rectified left/right image pair, focal length `f = 711.415 px`, and stereo baseline `B = 59.9701 mm`. OpenCV StereoSGBM computes disparity `d`. For each selected image point `(u, v)`, the app estimates depth and camera-coordinate position as

`Z = fB / d`, `X = (u - cx) Z / fx`, and `Y = (v - cy) Z / fy`.

It triangulates four manually selected corners of the visible upper front panel of a wooden crate and computes 3D Euclidean edge lengths. The default points are approximately `(303,257)`, `(611,236)`, `(302,403)`, and `(608,350)` in the left image. The first report figure outlines this panel; the app lets the viewer adjust its corners. The full crate extends below the image, so the measurement is of this visible panel, not the entire crate.

### Results

At the selected panel corners, the local median disparities are 23.00, 17.8125, 22.9375, and 17.3125 pixels. The corresponding depths are 1.855, 2.395, 1.860, and 2.464 m, with mean depth **2.144 m**. The top and bottom widths are 1.121 and 1.166 m; the left and right heights are 0.382 and 0.402 m. Their averages give an estimated panel size of **1.143 m wide by 0.392 m high**. Opposite-edge differences are approximately 4.5 cm for width and 2.0 cm for height, showing the effect of point selection and disparity uncertainty.

This is an image-based estimate, not a tape-measured crate dimension. Its accuracy depends on selecting true corners on the same face and on valid disparity near each point.

### Disparity feasibility check

The estimated disparity was compared pixel-by-pixel with the ETH3D non-occluded reference disparity. Of 214,454 reference-valid pixels, 192,481 had positive SGBM estimates, for **89.8% valid coverage**. Mean absolute disparity error was **0.241 px**, median error **0.172 px**, and 90th-percentile error **0.502 px**. This checks disparity quality; it is not a physical-size ground-truth comparison.

## Part 2: uncalibrated stereo derivation

The app detects SIFT features, applies a ratio test, and estimates `F` with RANSAC. In the verified app run, 526 matches passed the ratio check and 484 were RANSAC inliers. This demonstrates the correspondence stage without using the supplied intrinsics or baseline. The Part 2 derivation covers the normalized eight-point method, additional scene assumptions for metric recovery, triangulation, and conversion of edge lengths to meters. Its numerical example is illustrative, not a measurement of the ETH3D crate.

The key equations are `x'^T F x = 0` and the row form `[u'u, u'v, u', v'u, v'v, v', u, v, 1] f = 0`. After solving the null-space system, the matrix is constrained to rank two. Rectification and projective triangulation can then be derived.

An important geometric limitation is that an uncalibrated fundamental matrix alone does not determine metric dimensions. A metric result requires a self-calibration or metric-upgrade constraint and a known physical scale. The derivation distinguishes these steps: a known length sets scale only after the projective distortion has been resolved.

**Handwritten appendix:** The final PDF includes five original scanned handwritten pages for Part 2. The scan covers the epipolar derivation, example design-matrix row, metric recovery, triangulation, and illustrative size calculation.

## Part 3: room dimensions from RGB-D video

### Input and processing

The room demonstration uses 100 synchronized RGB/depth frames sampled every 200 frames from the Redwood bedroom sequence. The original sequence is 640 by 480 at 30 fps. For a compact app sample, each image is resized to 320 by 240, the intrinsics are scaled accordingly, and the matching camera-to-world poses are retained. Depth is stored in millimeters and converted to meters.

For each depth pixel, the app back-projects `(u, v, Z)` using the supplied intrinsics. It transforms the points with the dataset camera pose and combines them in a shared coordinate frame. The 5th-to-95th percentile envelope reduces extreme coordinate values. It does not explicitly distinguish walls from furniture. The horizontal envelope gives length and width; the vertical envelope gives height. In equations, `X_camera = Z K^-1 [u,v,1]^T`, and `[X_world,1]^T = T_camera_to_world [X_camera,1]^T`. For each axis `j`, the envelope extent is `Q95(X_j) - Q5(X_j)`. This estimates the observed scene envelope rather than fitting wall, floor, and ceiling planes.

### Results

The sampled reconstruction contains **178,520 points** from 100 keyframes. It estimates room dimensions of approximately **4.54 m by 4.81 m by 3.70 m**, giving a floor-area estimate of **21.83 m²**. Redwood reports a bedroom area of **21.01 m²**. The absolute area difference is 0.82 m², or **3.9%** relative to that published area.

The room-area comparison is approximate. The output depends on the sampled trajectory, depth quality, point-cloud envelope, and the dataset's room-area definition. The app uses camera poses supplied with the benchmark, so it does not claim to estimate poses from plain RGB video.

## Reuse of earlier coursework

The earlier Module 2 folder contains real checkerboard calibration images and ten object photos with recorded object dimensions. Its CSV lists the camera-to-object range as 2,940 mm for each measurement. Its saved camera matrix is a **single-camera** calibration; 2,940 mm is not a stereo baseline. Those files are useful as prior coursework and measurement context but cannot replace a matching stereo pair. The current stereo computation therefore uses the ETH3D pair and its stereo calibration.

## Limitations

- The crate dimensions are an estimate based on user-adjustable image points and computed disparity; the sample does not provide a tape-measured crate size.
- The room estimator uses RGB-D data and supplied camera poses. It is not a monocular RGB-video system and does not estimate camera motion itself.
- The bedroom is public benchmark data, not the student's home.
- Uncalibrated stereo alone has projective ambiguity and unknown metric scale. Absolute dimensions require additional assumptions or reference data.
- Only 100 keyframes are included in the repository; the original multi-gigabyte archives are not.

## References

1. Schöps, T., Schönberger, J. L., Galliani, S., Sattler, T., Schindler, K., Geiger, A., and Cremers, D. “A Multi-View Stereo Benchmark with High-Resolution Images and Multi-Camera Videos.” CVPR, 2017. [ETH3D benchmark](https://eth3d.ethz.ch/overview).
2. Park, J., Zhou, Q.-Y., and Koltun, V. “Colored Point Cloud Registration Revisited.” ICCV, 2017. [Redwood Indoor LiDAR-RGBD dataset](https://www.redwood-data.org/indoor_lidar_rgbd/).
3. Hartley, R. I. “In Defense of the Eight-Point Algorithm.” IEEE Transactions on Pattern Analysis and Machine Intelligence, 1997.
4. Hartley, R., and Zisserman, A. *Multiple View Geometry in Computer Vision*, second edition, Cambridge University Press, 2004.
5. OpenCV documentation, StereoSGBM and feature matching APIs. [OpenCV documentation](https://docs.opencv.org/).

