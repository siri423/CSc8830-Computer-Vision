# Part 2: handwritten uncalibrated-stereo derivation guide

## Important submission note

Use this guide to write the derivation in your own handwriting. The assignment says a typed derivation will not be accepted. Do not submit this guide PDF as the Part 2 work. Write the equations and calculations on clean paper, scan the pages with a document-scanner app or printer scanner, save one readable PDF, and append that scanned PDF to `Assignment7_Report.pdf`.

Use the eight image correspondences below as a worked example. They come from the ETH3D left/right pair used in the app. Image coordinates are in pixels. Small differences in the last digits are expected because the listed point coordinates are rounded to two decimal places.

## Page 1: derive the epipolar equation

For a corresponding point in the left and right images, define

`x = [u, v, 1]^T` and `x' = [u', v', 1]^T`.

The fundamental matrix `F` relates the two images through

`x'^T F x = 0`.

Write the entries of `F` as `f11` through `f33`. Expanding the equation gives

`u'u f11 + u'v f12 + u'f13 + v'u f21 + v'v f22 + v'f23 + u f31 + v f32 + f33 = 0`.

For each match, put the nine coefficients into one row:

`[u'u, u'v, u', v'u, v'v, v', u, v, 1]`.

The unknown vector is

`f = [f11, f12, f13, f21, f22, f23, f31, f32, f33]^T`.

The example image points are:

| Pair | Left point `(u, v)` | Right point `(u', v')` |
|---:|---:|---:|
| 1 | (161.94, 109.33) | (158.95, 109.29) |
| 2 | (256.34, 111.22) | (252.46, 111.15) |
| 3 | (406.73, 134.15) | (400.78, 134.00) |
| 4 | (627.24, 25.83) | (621.38, 25.80) |
| 5 | (121.97, 308.58) | (111.14, 308.71) |
| 6 | (206.34, 257.06) | (189.34, 257.04) |
| 7 | (366.62, 222.63) | (357.68, 222.87) |
| 8 | (554.77, 370.66) | (536.59, 370.59) |

Show the first row calculation using the original pixel coordinates:

`[158.95 × 161.94, 158.95 × 109.33, 158.95, 109.29 × 161.94, 109.29 × 109.33, 109.29, 161.94, 109.33, 1]`

`= [25740.3630, 17378.0035, 158.95, 17698.4226, 11948.6757, 109.29, 161.94, 109.33, 1]`.

## Page 2: normalize the image points

Large pixel coordinates make the linear system poorly scaled. Hartley normalization moves each point set to a zero-mean coordinate system and scales its average distance from the origin to `sqrt(2)`.

For each image point set, calculate the centroid `(mean u, mean v)`, then the mean Euclidean distance `d` from that centroid, then `s = sqrt(2) / d`. Transform each point using `u_n = s(u - mean u)` and `v_n = s(v - mean v)`.

For the left image, the centroid is `(337.74375, 192.43250)`, the mean distance is `180.98277` pixels, and the scale is `0.00781408`.

For the right image, the centroid is `(328.54000, 192.43125)`, the mean distance is `180.76251` pixels, and the scale is `0.00782360`.

The two transforms are:

```text
T_left = [ 0.00781408   0          -2.63915620 ]
         [ 0            0.00781408 -1.50368268 ]
         [ 0            0           1          ]

T_right = [ 0.00782360   0          -2.57036558 ]
          [ 0            0.00782360 -1.50550515 ]
          [ 0            0           1          ]
```

The normalized point pairs, rounded to six decimals, are:

```text
Pair    left (u_n, v_n)          right (u'_n, v'_n)
1       (-1.373744, -0.649369)   (-1.326804, -0.650464)
2       (-0.636095, -0.634601)   (-0.595219, -0.635912)
3       ( 0.539064, -0.455424)   ( 0.565177, -0.457143)
4       ( 2.262146, -1.301845)   ( 2.291063, -1.303656)
5       (-1.686073,  0.907586)   (-1.700851,  0.909718)
6       (-1.026799,  0.505004)   (-1.089045,  0.505473)
7       ( 0.225641,  0.235966)   ( 0.227980,  0.238141)
8       ( 1.695860,  1.392684)   ( 1.627700,  1.393843)
```

## Page 3: build and solve the linear system

For each normalized pair, create the row `[u'u, u'v, u', v'u, v'v, v', u, v, 1]`. Stack the eight rows to make `A`. Then write `A f = 0`.

The normalized design matrix is approximately:

```text
1.822690  0.861586 -1.326804  0.893571  0.422391 -0.650464 -1.373744 -0.649369 1
0.378616  0.377727 -0.595219  0.404501  0.403550 -0.635912 -0.636095 -0.634601 1
0.304666 -0.257395  0.565177 -0.246429  0.208194 -0.457143  0.539064 -0.455424 1
5.182720 -2.982609  2.291063 -2.949061  1.697158 -1.303656  2.262146 -1.301845 1
2.867758 -1.543668 -1.700851 -1.533852  0.825647  0.909718 -1.686073  0.907586 1
1.118231 -0.549973 -1.089045 -0.519019  0.255266  0.505473 -1.026799  0.505004 1
0.051442  0.053795  0.227980  0.053734  0.056193  0.238141  0.225641  0.235966 1
2.760352  2.266871  1.627700  2.363763  1.941182  1.393843  1.695860  1.392684 1
```

With eight non-degenerate pairs, solve the homogeneous system using singular value decomposition (SVD). The right singular vector associated with the null space gives the nine entries of the initial normalized matrix. One scale-equivalent null vector is:

```text
f = [-0.000336253,  0.287739270, -0.121024349,
     -0.284372637,  0.010374836, -0.637825577,
      0.119749098,  0.632784861,  0.002383284]^T
```

Reshape `f` into a 3 by 3 matrix:

```text
F0 = [-0.000336253   0.287739270  -0.121024349]
     [-0.284372637   0.010374836  -0.637825577]
     [ 0.119749098   0.632784861   0.002383284]
```

The singular values of this matrix are approximately `0.712181`, `0.701996`, and `0.0000207`. A fundamental matrix must have rank two, so set the smallest singular value to zero and reconstruct the matrix. The normalized rank-two result is:

```text
F_normalized = [-0.000352938   0.287742400  -0.121016859]
               [-0.284369443   0.010374237  -0.637827010]
               [ 0.119756633   0.632783447   0.002379902]
```

## Page 4: undo normalization and explain the size limitation

Return to pixel coordinates with

`F = T_right^T F_normalized T_left`.

The fundamental matrix is unchanged by multiplication by any nonzero scalar. Dividing by its lower-right entry gives this convenient scale:

```text
F = [-0.000002278   0.001857112  -0.456553781]
    [-0.001835342   0.000066956   0.080174468]
    [ 0.452718810  -0.101005351   1.000000000]
```

Check the result by substituting a point pair into `x'^T F x`. For the eight rounded pairs, the mean point-to-epipolar-line distance is about `0.0124` pixels. The exact last digits depend on point rounding.

The matrix lets us find the epipolar line `l' = F x` in the right image and rectify both images. It does not by itself give a metric 3D reconstruction. One projective camera pair can be written as `P_left = [I | 0]` and `P_right = [[e']_x F | e']`, where `e'` is the right epipole satisfying `F^T e' = 0`, and `[e']_x` is the skew-symmetric cross-product matrix. Triangulating corresponding points with these projective cameras recovers 3D points only up to a projective transformation.

To obtain physical dimensions, the projective reconstruction must first be upgraded to Euclidean geometry using valid self-calibration or camera constraints. Then a known physical reference length sets the scale. If the reconstructed reference-edge length is `r` and its measured real length is `L_ref`, write

`scale s = L_ref / r`,

`real target-edge length = s times reconstructed target-edge length`.

For a rectangular face, apply that equation to both adjacent edges to obtain width and height. For a polygon, apply it to every edge. Without a known metric reference or equivalent valid calibration constraint, absolute size is indeterminate; reporting a number of meters from `F` alone would be incorrect.

## What to hand in for Part 2

Write the point definitions and epipolar equation, expand it into the nine coefficients, show the first row calculation, show the normalization values and eight normalized pairs, write the eight design-matrix rows, explain the SVD and rank-two step, show the denormalized matrix and residual check, and finish with projective triangulation plus the metric-scale requirement. Use your own handwriting and scan it clearly. Append that scan to the report PDF. Keep this typed guide as a study aid only.

## References to cite in the report

- Hartley, R. I. “In Defense of the Eight-Point Algorithm.” *IEEE Transactions on Pattern Analysis and Machine Intelligence*, 1997.
- Schöps, T. et al. “A Multi-View Stereo Benchmark with High-Resolution Images and Multi-Camera Videos.” CVPR, 2017. [ETH3D](https://eth3d.ethz.ch/overview).
- OpenCV documentation for feature matching and fundamental-matrix estimation: [docs.opencv.org](https://docs.opencv.org/).
