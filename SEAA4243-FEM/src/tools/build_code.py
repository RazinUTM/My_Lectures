"""Run each companion script, write its README, and pack both into a zip under code/.

The published site does not carry the zips (artifacts cannot serve archives): it serves the .py
files and the READMEs as text and the page builds the same zip in the browser (store method,
same order, same timestamp), so the local zips here are the reference the page is tested against.
Also writes code/manifest.json used by the site builders.
"""
import json, os, subprocess, sys, tempfile, zipfile, shutil

HERE = os.path.dirname(os.path.abspath(__file__))
SITE = os.path.join(HERE, "..", "..")
CODE = os.path.join(SITE, "code")

PACKS = [
    dict(id="bar", zip="seaa4243-bar.zip", files=["fe_bar.py"],
         title="The axial bar: collocation, weighted residuals and Galerkin elements",
         explorers=["bar"], part="1D Bar Element Parts 1-2",
         does="Exact solution of the cantilever bar for four load shapes; collocation and the weighted "
              "residual method with a polynomial guess; linear and quadratic Galerkin elements with the "
              "element matrices, assembly, the support by row-column condensation, the reaction, end forces "
              "and stresses; Worked Examples 1.1, 1.2 and 2.1; a mesh study.",
         use=["Check your collocation or weighted residual system (print c['k'], c['r']).",
              "Check a hand-assembled [K], {R}, U, B1 and the element forces of a bar (fem(bar, ne, order)).",
              "Run the mesh study an assignment asks for and plot u(x) and F(x) against the exact solution."]),
    dict(id="beam", zip="seaa4243-beam.zip", files=["fe_beam.py"],
         title="The Euler-Bernoulli beam element",
         explorers=["beam"], part="1D Beam Element (Week 3)",
         does="Hermite shape functions, the 4 x 4 beam [k] and consistent load vector, assembly of a "
              "continuous beam, supports by row-column condensation, reactions, end forces, deflection, "
              "slope, moment and shear along the beam against the exact solution; the text's Worked Example 3.1.",
         use=["Check a hand-assembled beam [K], {R} and the nodal deflections and rotations.",
              "Draw the bending-moment and shear diagrams of your own beam and compare with the exact ones."]),
    dict(id="truss", zip="seaa4243-truss.zip", files=["fe_truss.py"],
         title="Plane trusses: the bar element at an angle",
         explorers=["truss"], part="Plane Truss and Frame, Part 1 (Week 4)",
         does="The bar transformation matrix, the 4 x 4 global element matrix, assembly of a plane truss, "
              "supports, nodal displacements, reactions, member forces and stresses; the text's Worked Example 4.1.",
         use=["Check your [T], [k] in global axes, [K] and member forces for a truss assignment.",
              "Change the geometry, areas and loads of your own truss and plot its deformed shape."]),
    dict(id="frame", zip="seaa4243-frame.zip", files=["fe_frame.py"],
         title="Plane frames: the beam-column element",
         explorers=["frame"], part="Plane Truss and Frame, Part 2 (Week 5)",
         does="The 6 x 6 beam-column element matrix, its transformation, member loads, assembly of a plane "
              "frame, supports, displacements, reactions and member end forces (N, V, M); the text's Worked Example 4.2.",
         use=["Check the member end forces and the moment diagram of a frame assignment.",
              "Model your own portal frame and compare a rigid joint with a pinned one."]),
    dict(id="buckling", zip="seaa4243-buckling.zip", files=["fe_buckling.py"],
         title="Buckling of beams and columns as an eigenproblem",
         explorers=["buckling"], part="Eigenproblems, Part 1 (Week 6)",
         does="The geometric stiffness matrix, the eigenproblem ([k] - P[kG]){d} = 0, critical loads and "
              "buckling modes for the classical end conditions against Euler; the text's Worked Example 5.2.",
         use=["Check the critical load of a column or a frame member by hand and by the eigenproblem.",
              "Run a mesh study of P_cr and plot the buckling modes."]),
    dict(id="vibration", zip="seaa4243-vibration.zip", files=["fe_vibration.py"],
         title="Free vibration of bars, beams and plane frames",
         explorers=["vibration"], part="Eigenproblems, Part 2 (Week 7)",
         does="Consistent mass matrices of the bar, beam and frame elements, the eigenproblem "
              "([k] - w^2 [m]){d} = 0, natural frequencies and mode shapes against the exact ones; "
              "the text's Worked Examples 5.1 and 5.3.",
         use=["Check the natural frequencies of a bar, beam or frame by hand and by the code.",
              "Run a mesh study of the first frequencies and plot the mode shapes."]),
    dict(id="shape", zip="seaa4243-shape-functions.zip", files=["fe_shape_functions.py"],
         title="Shape functions of the 4-node and 8-node rectangles",
         explorers=["shape"], part="Heat Transfer Part 1",
         does="N_i at a point, the two checks (Kronecker delta, partition of unity), "
              "interpolation of a nodal field, gradient and heat flux; maps of N_i.",
         use=["Check N_i, T(x, y) and the flux at any point of an assignment element.",
              "Plot the Q4 and Q8 shape functions for a report (plot_shape_functions)."]),
    dict(id="heat", zip="seaa4243-heat-q4.zip", files=["fe_heat_q4.py"],
         title="Steady 2D heat conduction with 4-node elements",
         explorers=["heat"], part="Heat Transfer Part 2",
         does="Element matrix [k] (s1-s4), source and edge-flux loads, assembly, "
              "known temperatures by row-column elimination, heat flows at the fixed nodes, "
              "temperature and flux at any point; mesh study; contour plot.",
         use=["Check your hand-assembled [K], {R} and temperatures (print res['K']).",
              "Run the mesh study a project needs: change Nx, Ny and watch the value converge.",
              "Change the edges dict and Q for your own plate, including a source in part of it."]),
    dict(id="ps", zip="seaa4243-plane-stress.zip", files=["fe_plane_stress.py"],
         title="Plane stress and plane strain with 4-node and 8-node elements",
         explorers=["cant", "stress"], part="Plane Stress Parts 1-3",
         does="[E], [B] and [k] by Gauss quadrature, consistent edge loads, the cantilever "
              "solve with reactions, stresses at any point, principal stresses, von Mises, "
              "averaged and unaveraged nodal stresses; Timoshenko beam check; contour plot.",
         use=["Check the 2 x 2 cantilever of the text step by step (K, U, reactions, stresses).",
              "Run the 4-node versus 8-node convergence study against beam theory.",
              "Show why the stress at a fixed corner keeps growing with refinement."]),
]
ALL = dict(id="all", zip="seaa4243-fem-python-all.zip",
           files=[f for p in PACKS for f in p["files"]],
           title="All companion code (bar, beam, truss, frame, buckling, vibration, shape functions, heat conduction, plane stress)")

STAMP = (2026, 10, 1, 0, 0, 0)


def run(script):
    """Run a script in a scratch directory; return its stdout, fail loudly on error."""
    with tempfile.TemporaryDirectory() as tmp:
        r = subprocess.run([sys.executable, os.path.join(CODE, script)], cwd=tmp,
                           capture_output=True, text=True, timeout=300)
        if r.returncode:
            raise SystemExit(f"{script} failed:\n{r.stderr}")
        return r.stdout


def readme(pack, outputs):
    L = ["SEAA 4243 Finite Element Method - Python companion code",
         "=" * 56, "", pack["title"], ""]
    if "does" in pack:
        L += ["Goes with: " + pack["part"] + " (" + ", ".join(
            {"bar": "Bar Explorer", "beam": "Beam Explorer", "truss": "Truss Explorer", "frame": "Frame Explorer",
             "buckling": "Buckling Explorer", "vibration": "Vibration Explorer", "shape": "Shape Function Explorer", "heat": "Heat Conduction Explorer",
             "cant": "Cantilever Explorer", "stress": "Stress Recovery Explorer"}[e]
            for e in pack["explorers"]) + ")", "",
              "What it does", "  " + pack["does"], ""]
    L += ["Files"] + [f"  {f}" for f in pack["files"]] + [""]
    L += ["Quick start",
          "  1. Install Python 3.8 or newer, then:  pip install numpy matplotlib",
          "     (matplotlib is optional; without it the scripts skip the plots).",
          "  2. Run a script:  python " + pack["files"][0],
          "     It reproduces the course example. Compare the printout with the",
          "     expected output below: if they agree, your setup is right.",
          "  3. Read the docstring at the top of each file: notation, numbering,",
          "     units, and how to call the functions for your own problem.", ""]
    if "use" in pack:
        L += ["For an assignment or project"] + [f"  - {u}" for u in pack["use"]] + [
              "  - A hand calculation is still a hand calculation: use the script to",
              "    check your numbers and to go beyond what is practical by hand.", ""]
    for f in pack["files"]:
        L += [f"Expected output: python {f}", "-" * 40] + ["  " + s for s in outputs[f].rstrip().splitlines()] + [""]
    L += ["Licence",
          "  Code: MIT licence. Use, change and share it, keeping this notice.",
          "  Course SEAA 4243, Faculty of Civil Engineering, Universiti Teknologi Malaysia.", ""]
    return "\r\n".join(L)          # CRLF so the file reads cleanly in Notepad too


def write_zip(pack, outputs):
    path = os.path.join(CODE, pack["zip"])
    folder = pack["zip"][:-4]
    text = readme(pack, outputs)
    with open(os.path.join(CODE, folder + "-README.txt"), "w", encoding="utf-8", newline="") as fh:
        fh.write(text)
    with zipfile.ZipFile(path, "w", zipfile.ZIP_STORED) as z:
        def add(name, data):
            zi = zipfile.ZipInfo(f"{folder}/{name}", STAMP)
            zi.compress_type = zipfile.ZIP_STORED
            z.writestr(zi, data)
        add("README.txt", text)
        for f in pack["files"]:
            with open(os.path.join(CODE, f), encoding="utf-8") as fh:
                add(f, fh.read())
    return path


if __name__ == "__main__":
    outputs = {}
    for p in PACKS:
        for f in p["files"]:
            outputs[f] = run(f)
            print(f"ran {f}: {len(outputs[f].splitlines())} lines")
    manifest = {}
    for p in PACKS + [ALL]:
        path = write_zip(p, outputs)
        size = os.path.getsize(path)
        manifest[p["id"]] = dict(zip=p["zip"], files=p["files"], title=p["title"], readme=p["zip"][:-4] + "-README.txt",
                                 explorers=p.get("explorers", []), bytes=size)
        print(f"wrote {p['zip']}  {size / 1024:.1f} kB")
    with open(os.path.join(CODE, "manifest.json"), "w") as fh:
        json.dump(manifest, fh, indent=1)
    shutil.rmtree(os.path.join(CODE, "__pycache__"), ignore_errors=True)
