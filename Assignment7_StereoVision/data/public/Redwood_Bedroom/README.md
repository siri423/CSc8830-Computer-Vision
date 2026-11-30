# Redwood bedroom sample

This folder contains a small, reproducible sample from the Redwood Indoor LiDAR-RGBD dataset. It includes 100 color/depth frame pairs sampled every 200 frames from the first 20,000 frames, resized to 320 by 240 pixels, plus the matching camera-to-world poses from the published trajectory. The preview video is an accelerated sequence made from those color frames.

Depth values remain in millimeters. The original 640 by 480 camera intrinsics (fx = fy = 525 px, cx = 319.5 px, cy = 239.5 px) are scaled by one half for the resized images. The room estimator uses the provided trajectory and depth maps to fuse points in a common coordinate system.

The official Redwood page reports a 21.01 square meter bedroom area. The app compares its estimated floor area with that published reference. The comparison is approximate because the app uses sparse frames and a percentile envelope.

Source: [Redwood Indoor LiDAR-RGBD dataset](https://www.redwood-data.org/indoor_lidar_rgbd/).

License: public domain with attribution. Please cite Park, Zhou, and Koltun, "Colored Point Cloud Registration Revisited," ICCV 2017.
