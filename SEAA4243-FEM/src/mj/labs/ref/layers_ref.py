# SPDX-License-Identifier: MIT
"""Reference numbers of the layered Explorers: runs the ref_<lab>.py beside this file and writes layers_ref.json,
{lab id: {name: number}}. The browser test (src/tools/functest_layers.cjs) compares each Explorer's own values with it.

    python3 layers_ref.py                  # every lab: layers_ref.json written afresh
    python3 layers_ref.py bar-knob ...     # the named labs only: printed, and their entries replaced in layers_ref.json"""
import fcntl, importlib.util, json, pathlib, sys, tempfile

HERE = pathlib.Path(__file__).resolve().parent
OUT = HERE / "layers_ref.json"
sys.path.insert(0, str(HERE.parents[3] / "code"))     # code/fe_*.py for the references that use them


def load(path):
    spec = importlib.util.spec_from_file_location(path.stem, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    return {k: float(v) for k, v in m.ref().items()}


if __name__ == "__main__":
    want = sys.argv[1:]
    out = {}
    for f in sorted(HERE.glob("ref_*.py")):
        lab = f.stem[4:].replace("_", "-")
        if want and lab not in want: continue
        out[lab] = load(f)
        print(f"{lab}: {len(out[lab])} numbers")
        if want: [print(f"  {k:34s} {v: .10g}") for k, v in sorted(out[lab].items())]
    missing = [w for w in want if w not in out]
    if missing: raise SystemExit(f"no ref_<lab>.py for {missing}")
    with open(pathlib.Path(tempfile.gettempdir()) / "seaa4243-layers_ref.lock", "w") as lock:
        fcntl.flock(lock, fcntl.LOCK_EX)
        if want and OUT.exists(): out = dict(json.loads(OUT.read_text()), **out)
        OUT.write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
