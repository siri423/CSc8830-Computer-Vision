# Part 2: handwritten uncalibrated-stereo derivation guide

The assignment says this part must be handwritten or scanned. Use these steps as a reference, write the derivation by hand, and scan the pages. Do not submit this typed guide instead of your own handwritten pages.

## 1. Point correspondence model

For a matching point in the left and right images, write

`x = (u, v, 1)^T` and `x' = (u', v', 1)^T`.

The epipolar constraint is

`x'^T F x = 0`,

where `F` is the 3 by 3 fundamental matrix. It relates image points without requiring camera intrinsics or the camera baseline.

## 2. Build the linear system

For each pair, flatten the constraint into one row:

`[u'u, u'v, u', v'u, v'v, v', u, v, 1] f = 0`,

where `f` contains the nine entries of `F` in row-major order. Stack the rows from at least eight non-degenerate matches into `A`; then solve `A f = 0` by taking the right singular vector of `A` associated with the smallest singular value. Enforce rank two by setting the smallest singular value of the reshaped matrix to zero, then normalize the matrix by any nonzero entry. The overall scale of `F` has no meaning.

For a long handwritten derivation, first normalize both image point sets so their mean is at the origin and their average distance from the origin is `sqrt(2)`. Solve using the normalized coordinates, enforce rank two, and undo the two normalizations. This improves numerical conditioning.

## 3. ETH3D point pairs used for the example

These are SIFT matches selected from different parts of the left/right image pair. Coordinates are in pixels. Copy the table by hand and show at least the first design-matrix row explicitly.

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

For pair 1, the unnormalized design row is approximately:

`[25740.36, 17378.00, 158.95, 17698.42, 11948.68, 109.29, 161.94, 109.33, 1]`.

The remaining rows follow the same formula. If using normalized points, first calculate the two similarity transforms and show that step in the handwritten work.

## 4. Example matrix from the eight-point calculation

With Hartley-normalized coordinates, rank-two enforcement, and scale chosen so `F[2,2] = 1`, the example gives approximately:

```text
F = [ -0.0000023702   0.0018716873  -0.4599894610 ]
    [ -0.0018497839   0.0000674669   0.0831966621 ]
    [  0.4561796280  -0.1041673830   1.0000000000 ]
```

Rounding of the point coordinates changes the last digits. Since F is scale-invariant, a nonzero scalar multiple is also a valid representation. The average point-to-epipolar-line residual for these rounded pairs is about 0.009 pixels.

## 5. From epipolar geometry to size

The fundamental matrix gives epipolar lines and can be used to compute rectifying homographies `H1` and `H2`. Rectified matches share approximately the same vertical coordinate. A projective reconstruction can then be obtained by triangulating the rectified correspondences with projective camera matrices.

**State the scale limitation clearly:** `F` alone does not determine metric 3D coordinates or absolute object size. A metric result needs a self-calibration/metric-upgrade constraint and a known length or another valid scale constraint. Once a metric reconstruction `X` is available, a known reference edge sets scale:

`s = L_known / ||X_a - X_b||`,

`L_target = s ||X_c - X_d||`.

This step is valid only after the reconstruction has been upgraded to Euclidean geometry. A projective reconstruction cannot be made metric by multiplying all coordinates by one scale factor alone.

## 6. What to handwrite

1. Define the two image points and derive `x'^T F x = 0`.
2. Expand the equation into the nine-term row shown above.
3. Substitute the first point pair and show its row calculation.
4. Explain stacking at least eight rows, the null-space/SVD solution, and rank-two enforcement.
5. Show the example `F` matrix and a residual check.
6. Explain rectification, projective triangulation, and why self-calibration plus a metric-scale constraint are required before reporting an absolute size.

