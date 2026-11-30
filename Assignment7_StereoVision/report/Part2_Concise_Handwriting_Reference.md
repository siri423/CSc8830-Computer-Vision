# Part 2: concise handwriting reference

**Use this as a study sheet. Do not submit this typed PDF as the handwritten work. Rewrite the derivation by hand, scan it as a PDF, and append the scan to the report.**

## 1. Epipolar equation and design row

For a matching left and right image point, let `x = [u, v, 1]^T` and `x' = [u', v', 1]^T`. The fundamental matrix satisfies `x'^T F x = 0`.

Writing the nine entries of `F` in row order gives:

`u'u f11 + u'v f12 + u' f13 + v'u f21 + v'v f22 + v' f23 + u f31 + v f32 + f33 = 0`.

So each match gives the row `[u'u, u'v, u', v'u, v'v, v', u, v, 1]` in the system `A f = 0`.

Use these eight matched points from the ETH3D pair. Coordinates are in pixels.

| Pair | Left `(u, v)` | Right `(u', v')` |
|---:|---:|---:|
| 1 | (161.94, 109.33) | (158.95, 109.29) |
| 2 | (256.34, 111.22) | (252.46, 111.15) |
| 3 | (406.73, 134.15) | (400.78, 134.00) |
| 4 | (627.24, 25.83) | (621.38, 25.80) |
| 5 | (121.97, 308.58) | (111.14, 308.71) |
| 6 | (206.34, 257.06) | (189.34, 257.04) |
| 7 | (366.62, 222.63) | (357.68, 222.87) |
| 8 | (554.77, 370.66) | (536.59, 370.59) |

Show this first-row calculation:

```text
[158.95×161.94, 158.95×109.33, 158.95,
 109.29×161.94, 109.29×109.33, 109.29, 161.94, 109.33, 1]
= [25740.3630, 17378.0035, 158.95, 17698.4226,
   11948.6757, 109.29, 161.94, 109.33, 1]
```

## 2. Normalize points and form A

To keep the calculation well-scaled, use `u_n = s(u - mean_u)` and `v_n = s(v - mean_v)`, where `s = sqrt(2) / mean_distance`.

| Image | Centroid | Mean distance | Scale |
|---|---:|---:|---:|
| Left | (337.74375, 192.43250) | 180.98277 px | 0.00781408 |
| Right | (328.54000, 192.43125) | 180.76251 px | 0.00782360 |

The transforms are `T_left = [[0.00781408,0,-2.63915620],[0,0.00781408,-1.50368268],[0,0,1]]` and `T_right = [[0.00782360,0,-2.57036558],[0,0.00782360,-1.50550515],[0,0,1]]`.

Normalized point pairs, rounded to six decimals:

```text
1  (-1.373744,-0.649369)   (-1.326804,-0.650464)
2  (-0.636095,-0.634601)   (-0.595219,-0.635912)
3  ( 0.539064,-0.455424)   ( 0.565177,-0.457143)
4  ( 2.262146,-1.301845)   ( 2.291063,-1.303656)
5  (-1.686073, 0.907586)   (-1.700851, 0.909718)
6  (-1.026799, 0.505004)   (-1.089045, 0.505473)
7  ( 0.225641, 0.235966)   ( 0.227980, 0.238141)
8  ( 1.695860, 1.392684)   ( 1.627700, 1.393843)
```

For each normalized pair, make the same nine-term row. The eight rows of `A` are:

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

## 3. Solve for F and explain the size result

Solve `A f = 0` with SVD. Reshape the null-space vector into a 3×3 matrix. Its singular values are approximately `0.712181, 0.701996, 0.0000207`; set the smallest to zero to enforce rank two. After undoing normalization with `F = T_right^T F_normalized T_left` and choosing `F[2,2] = 1`, the result is:

```text
F = [-0.000002278   0.001857112  -0.456553781]
    [-0.001835342   0.000066956   0.080174468]
    [ 0.452718810  -0.101005351   1.000000000]
```

The mean point-to-epipolar-line distance for the rounded matches is about `0.0124 px`.

`F` gives epipolar lines and supports rectification. Triangulation from the uncalibrated pair gives projective 3D points, not absolute lengths. Before measuring an object, upgrade the reconstruction to metric geometry using valid calibration or self-calibration constraints. Then use a known real edge to set scale: `scale = known_length / reconstructed_reference_length`; `target_length = scale × reconstructed_target_length`. Apply this to both adjacent edges for a rectangular face. Without a known length or equivalent metric constraint, the absolute size cannot be determined from `F` alone.

The report cites Hartley’s eight-point algorithm, ETH3D, and OpenCV. Keep the citations in the final report.
