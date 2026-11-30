# ETH3D sample data

This folder contains a small local sample for developing the Assignment 7 stereo demonstration. The source is the ETH3D stereo benchmark. The benchmark includes calibrated stereo images, synchronized multi-camera indoor sequences, camera parameters, and laser-scanned reference geometry.

The `delivery_area_1s` pair is used for the object-size workflow. The `room_video_sample/delivery_area` files contain 32 timestamp-matched frames from cameras 6 and 7, camera calibration metadata, and the reference scan files. The source archive is a video sequence stored as timestamped images, so the app can inspect corresponding frames without converting or recompressing the original data.

The existing Module 2 checkerboard photos and box measurements are kept as background and comparison material only. They were collected with one camera and cannot be treated as stereo input.

Source and license: [ETH3D Stereo Benchmark](https://eth3d.ethz.ch/overview), [dataset downloads](https://eth3d.ethz.ch/datasets), [data format and calibration details](https://eth3d.ethz.ch/documentation). ETH3D states that its data is licensed under Creative Commons Attribution-NonCommercial-ShareAlike 4.0. Cite the benchmark paper and dataset in the final report, and retain the license notice when redistributing derived material.
