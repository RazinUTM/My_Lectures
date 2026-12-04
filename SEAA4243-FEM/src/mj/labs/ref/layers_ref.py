# SPDX-License-Identifier: MIT
"""Reference numbers of the layered Explorers: runs every ref_<lab>.py beside this file and writes layers_ref.json,
{lab id: {name: number}}. The browser test (src/tools/functest_layers.cjs) compares each Explorer's own values with it.

    python3 layers_ref.py          # all
    python3 layers_ref.py bar-knob # one, printed"""
import importlib.util, json, pathlib, sys

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[3] / "code"))     # code/fe_bar.py for the references that use it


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
    if not want: (HERE / "layers_ref.json").write_text(json.dumps(out, indent=1, sort_keys=True) + "\n")
