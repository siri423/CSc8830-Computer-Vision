# Short demonstration recording script

Plan for about three minutes. Record the browser and the app. You do not need to appear on camera.

## Before recording

1. Open the live app from the Assignment 7 README, or run it locally with `streamlit run app.py`.
2. Close unrelated tabs and make the browser window large enough to read.
3. Start the recording, then show the Assignment 7 title and the three sections.

## What to say and show

**Opening, 15 seconds**

“This is my Assignment 7 demonstration. It covers calibrated stereo object sizing, uncalibrated stereo geometry, and room sizing from RGB-D video frames. I use public benchmark data and identify the source scene for each result.”

**Part 1, about 60 seconds**

Open **Part 1: Stereo size**. Show the left and right views, then the disparity image and validation numbers.

“The stereo pair is from ETH3D. The app computes disparity with StereoSGBM. For each pixel with a valid disparity, depth is estimated from Z equals focal length times baseline divided by disparity. The app then converts the selected image points into 3D coordinates and measures the four edges of the marked face. On this sample, the mean disparity error against the benchmark reference is about 0.24 pixels. The displayed object size is approximate because it depends on point placement.”

Show the four marked points and the width, height, and estimated depth. If a point is off the crate face, adjust its coordinates before presenting the values.

**Part 2, about 35 seconds**

Open **Part 2: Derivation**. Show the estimated fundamental matrix and the inlier count.

“For uncalibrated stereo, matched points constrain the fundamental matrix through the epipolar equation. The matrix supports rectification and projective reconstruction. A fundamental matrix alone does not determine metric size, so my handwritten derivation explains the additional scale or self-calibration constraint needed.”

**Part 3, about 60 seconds**

Open **Part 3: Room size**. Play part of the accelerated RGB-D preview, move the frame selector, and show the depth view, 3D envelope plot, and measurements.

“This is a residential bedroom sequence from the Redwood dataset. Color and depth are synchronized, and the dataset supplies camera poses. The app unprojects the depth pixels, transforms them into a shared coordinate system, and estimates the room envelope from the point cloud. It estimates a floor area of about 21.83 square meters compared with the dataset's published 21.01 square meters. The area difference is about 3.9 percent. This result uses RGB-D data and provided poses, rather than plain phone video.”

**Close, 10 seconds**

“The code, dataset citations, report, and run instructions are in the Assignment 7 folder in my GitHub repository. Thank you.”

## Recording reminders

- Show the app actually running and the output changing when you move the room frame selector.
- Do not describe the public bedroom as your own room.
- Do not claim the fundamental matrix alone gives a metric size.
- After recording, watch the saved video once to confirm the text is readable and the app is visible.
