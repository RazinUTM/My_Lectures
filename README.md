# My Lectures

Teaching material, Faculty of Civil Engineering, Universiti Teknologi Malaysia. One folder per course.

Website (GitHub Pages): <https://razinutm.github.io/My_Lectures/>

## Courses

| Course | Folder | Contents |
|---|---|---|
| SEAA 3012 Civil Engineering Laboratory II | [`SEAA3012-CE-Lab-II/`](SEAA3012-CE-Lab-II/) | S2 Influence Lines |
| SEAA 4243 Finite Element Method | [`SEAA4243-FEM/`](SEAA4243-FEM/) | 1D Bar Element (Parts 1–2; beam, truss, frame, buckling and vibration to follow); 2D Heat Transfer (Parts 1–2), Plane Stress (Parts 1–3), ANSYS demo |
| SEAA 4333 Reinforced Concrete Design II | [`SEAA4333-RCD2/`](SEAA4333-RCD2/) | Unit 1 Staircases I; Units 2–14 to follow |

## Research primers

| Primer | Folder | Contents |
|---|---|---|
| NURBS–meshfree research primer | [`Research-NURBS-Meshfree/`](Research-NURBS-Meshfree/) | Part 1 Foundations: B-splines, NURBS and reproducing kernels, with the B-spline and RK Explorer; Parts 2–4 planned |

## How the repository is organised

```
My_Lectures/
├── README.md                     this index
├── index.html                    landing page of the website
├── .nojekyll                     serve files as they are (no Jekyll build)
├── SEAA3012-CE-Lab-II/           one folder per course: <course code>-<short name>
│   ├── README.md                 list of topics in the course
│   └── S2-influence-lines/       one folder per topic, lab or week
│       ├── index.html            interactive course page (opens in any browser)
│       ├── pdf/                  built handouts
│       ├── notes/ slides/ exercises/ activity/   LaTeX sources
│       ├── shared/ figures/ web/                 shared data, figures, page sources
│       └── build.sh
├── <next course code>-<short name>/
└── Research-<topic>/             research primers: same page layout, no course code (see its README)
```

Conventions: no spaces in folder names; course code first so courses sort together; each topic
folder builds on its own with its own `build.sh`; answer keys and instructor-only files are not
committed (see `.gitignore`).

## Copyright

© 2026 Ahmad Razin Zainal Abidin and Universiti Teknologi Malaysia (Faculty of Civil Engineering). Free to share and adapt for non-commercial teaching and learning.
