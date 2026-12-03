# Assignment 7: Stereo Vision and Room Sizing

This project demonstrates the three parts of CSc 8830 Assignment 7 with public benchmark data. The room example is a residential bedroom from the Redwood Indoor LiDAR-RGBD dataset; it is not a recording of my home.

**Live app:** [Calibrated Stereo and Room Sizing](https://csc8830-assignment7-stereo.streamlit.app/)

## Run the app

From this folder, install the packages and start Streamlit:

```bash
python -m pip install -r requirements.txt
streamlit run app.py
```

The application has an Overview tab and three assignment sections:

1. **Calibrated stereo object sizing** computes dense disparity with OpenCV StereoSGBM, compares it with the ETH3D reference disparity, and triangulates four selected corners of the visible upper front panel of a crate.
2. **Uncalibrated stereo** estimates a fundamental matrix from image matches and explains the extra metric constraint needed to report a real-world size.
3. **Room sizing** fuses depth points from sampled bedroom video frames using the dataset camera poses, then estimates the room envelope and floor area.

The image coordinates in Part 1 can be edited in the app. The default points outline the visible upper front panel. They are approximate corner selections; the full crate extends below the image, so the result describes the panel rather than the full crate.

## Data and results

The compact ETH3D stereo pair, calibration, reference disparity, and validity mask are included in `data/public/ETH3D/two_view_training/delivery_area_1s/`. The local public benchmark sample is small enough to run without downloading data.

The Redwood sample contains 100 color/depth frame pairs and the matching trajectory entries. The original multi-gigabyte archives are not included in the repository. Data details and resizing are documented in `data/public/Redwood_Bedroom/README.md`.

The current run produces:

- Stereo disparity valid-pixel coverage: 89.8%
- Mean absolute disparity error against ETH3D reference: 0.241 px
- Visible front-panel estimate at the default points: about 1.14 m wide by 0.39 m high, at about 2.14 m mean depth
- Redwood bedroom estimate from 100 sampled RGB-D frames: about 4.54 m by 4.81 m by 3.70 m, with an estimated floor area of 21.83 m²
- Published Redwood bedroom area: 21.01 m²; estimated area difference: 3.9%

These are benchmark outputs, not hand measurements. The stereo box size depends on where the four points are placed. The room estimate uses the benchmark's provided poses and depth, and a 5th-to-95th percentile point-cloud envelope; it is not a test of plain RGB phone video or camera-pose estimation.

## Assignment documents

- [Complete Part 2 derivation reference](report/Assignment7_Part2_Complete_Reference.pdf): the existing epipolar calculation plus the metric-upgrade and object-dimension steps. It is a typed reference, not the required handwritten appendix.

- `report/Assignment7_Report.pdf` is the written report draft.
- `report/Part2_Concise_Handwriting_Reference.pdf` contains a compact worked example with point pairs, normalization values, full design matrix, and final result. It is a reference only; write the submitted derivation yourself.
- `report/Handwritten_Derivation_Guide.pdf` gives the worked equations, point pairs, normalization calculations, design matrix, and scale explanation for Part 2. The assignment requires the derivation itself to be handwritten or scanned. Write the derivation by hand, scan it with a document-scanner app or printer scanner, and append it to the report before submitting.

Do not upload the report until the handwritten Part 2 pages have been appended. A clear scanner-generated PDF is required; a casual camera photo of paper is not acceptable.

## Data sources and citations

**ETH3D stereo benchmark** provides the rectified left/right pair, camera calibration, and reference disparity used in Part 1. The local sample is from the `delivery_area_1s` scene. ETH3D data is distributed under CC BY-NC-SA 4.0; retain attribution and the license notice.

Schöps, T., Schönberger, J. L., Galliani, S., Sattler, T., Schindler, K., Geiger, A., and Cremers, D. (2017). *A Multi-View Stereo Benchmark with High-Resolution Images and Multi-Camera Videos*. CVPR.

**Redwood Indoor LiDAR-RGBD dataset** provides the residential bedroom RGB-D sequence, registered depth, camera trajectory, and reference reconstruction. The data is public domain with attribution.

Park, J., Zhou, Q.-Y., and Koltun, V. (2017). *Colored Point Cloud Registration Revisited*. ICCV.

The report includes links to both datasets and describes the scope and limitations of each result.
