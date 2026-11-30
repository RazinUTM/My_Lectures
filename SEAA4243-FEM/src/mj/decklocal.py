"""Decks built locally (not yet published to claude.ai): the images a slide uses are referenced as /_blob/<id>
like the published decks, with the id taken from the file's own sha256, so that build_part.py maps them back to
the local files in the same way. Used by the 1D decks (build_b1.py, build_b2.py)."""
import hashlib, json, pathlib, re

HERE = pathlib.Path(__file__).parent
WEB = HERE / "web_img"
POSES = {"wave": "avatar-wave.png", "explain": "avatar-explain.png", "head": "avatar-head.png"}


def _sha(p):
    return hashlib.sha256(pathlib.Path(p).read_bytes()).hexdigest()


def prepare(root):
    """Write <root>/_avatar.json (the lecturer's avatar in the deck, as for the published decks)."""
    root = pathlib.Path(root); root.mkdir(parents=True, exist_ok=True)
    av = {k: "/_blob/" + _sha(WEB / f)[:32] for k, f in POSES.items()}
    (root / "_avatar.json").write_text(json.dumps(av, indent=1) + "\n")
    return av


def finish(root, extra_files=()):
    """After Deck.write(): list every /_blob/<id> the slides use in <root>/_blobsha.json (id -> sha256 of the file)."""
    root = pathlib.Path(root)
    files = [WEB / f for f in POSES.values()] + [pathlib.Path(f) for f in extra_files]
    by_id = {_sha(f)[:32]: _sha(f) for f in files}
    used = set()
    for s in (root / "project" / "slides").glob("*.html"):
        used |= set(re.findall(r"/_blob/([0-9a-f]{32})", s.read_text()))
    missing = used - set(by_id)
    if missing:
        raise SystemExit(f"blobs without a local file: {sorted(missing)}")
    (root / "_blobsha.json").write_text(json.dumps({i: by_id[i] for i in sorted(used)}, indent=1) + "\n")
