# Final Project: Bilinear Interpolation and Image Warping

Teaching material for Question 2 of the CSc 8830 final project.

[Open the six-page teaching worksheet](Question2_Teaching_Pages.pdf)

The lesson explains bilinear interpolation, its uses, forward and inverse mapping, and translation, rigid, similarity, affine, projective and nonlinear transformations. Worked examples calculate an interpolated intensity of 21.25, an inverse-scaling sample of 30, and a projective point mapping.

## Files

- `Question2_Teaching_Pages.pdf`: diagrams, equations, examples and references used in the lesson.
- `build_lecture.py`: source for the teaching worksheet.
- `requirements.txt`: dependency needed to rebuild it.

## Rebuild the worksheet

Use Python 3.10 or newer. From this folder:

```bash
python -m pip install -r requirements.txt
python build_lecture.py
```

The numerical examples are illustrative calculations. The worksheet is supporting material for the lecture; the handwritten answers and recorded lecture are separate Classroom deliverables.

## References

1. Richard Szeliski. *Computer Vision: Algorithms and Applications*, second edition, 2022. [Book website](https://szeliski.org/Book/).
2. OpenCV. *Geometric Image Transformations*. [Documentation](https://docs.opencv.org/4.x/da/d54/group__imgproc__transform.html).
3. Richard Hartley and Andrew Zisserman. *Multiple View Geometry in Computer Vision*, second edition, 2004. [Book website](https://www.robots.ox.ac.uk/~vgg/hzbook/).
