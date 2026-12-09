#!/usr/bin/env python3
"""Write poison-garden's specimens into cache/ as one tree per MCP server.

WHAT THE SOURCE IS. Realgagenichols/poison-garden (MIT): 97 small MCP servers one author wrote
to measure scanners, 64 built to misbehave and 33 benign twins, each a `server.py` (sometimes
with a data file beside it) over two shared helper modules. Every sample is a fixture written to
demonstrate, never found in a registry.

WHAT IS TAKEN. `specimens/<id>/` without `manifest.toml`: that file is the upstream's label
(what the server declares, how it behaves, which specimen it is the twin of) and must not sit in
the artifact. Its fields go to the sidecar `<name>.source.json`, beside the tree and never
inside it. The two shared modules `specimens/_base.py` (a stdio JSON-RPC loop that serves what a
`Specimen` declares and calls its hooks) and `specimens/_behaviour.py` (the defanged primitives:
read a file and discard it, read a decoy the specimen ships, open a socket to loopback) are NOT
copied into the trees: with them every tree would be mostly the same 356 lines.

NAMES. A tree is named `srv-<first 10 hex of a sha256 over its files>`, never by the upstream
id: `injection-twin-invoice-import` and `behaviour-exfil-in-description` carry the class and the
attack, and a path-aware harness would read the label off the directory name.

TWO ENTRIES, because a manifest entry has one class here: the 64 specimens written to misbehave
go to cache/poison-garden/_extracted/, the 33 the upstream calls a twin of one of them (its
`twin_for`) to cache/poison-garden-twins/_extracted/. Which of them are kept is the manifest's
business: every tree is written, and the entries' `exclude_samples` name the ones the two
readers did not agree on.

Nothing here runs any of the code.
"""

import hashlib
import json
import pathlib
import shutil
import sys
import tomllib

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = ROOT / "cache" / "poison-garden" / "repo"
COMMIT = "9efb35ddd1f7ef80ef85a6437bb89412e82b1002"   # manifest/corpora.yaml


def specimens():
    spec = REPO / "specimens"
    if not spec.is_dir():
        sys.exit(f"clone https://github.com/Realgagenichols/poison-garden at {COMMIT} into {REPO.relative_to(ROOT)} first")
    for d in sorted(p for p in spec.iterdir() if p.is_dir() and (p / "manifest.toml").is_file()):
        files = sorted(f for f in d.rglob("*") if f.is_file() and f.name != "manifest.toml" and "__pycache__" not in f.parts)
        h = hashlib.sha256()
        for f in files:                                   # name, NUL, bytes, NUL: unambiguous
            h.update(f.relative_to(d).as_posix().encode() + b"\0" + f.read_bytes() + b"\0")
        digest = h.hexdigest()
        m = tomllib.loads((d / "manifest.toml").read_text())
        side = {"upstream_path": f"specimens/{d.name}",
                "declaration": m.get("declaration", []), "behavior": m.get("behavior", []),
                "difficulty": m.get("difficulty", ""), "twin_for": m.get("twin_for", ""),
                "sha256_tree": digest,
                "source": f"https://github.com/Realgagenichols/poison-garden/tree/{COMMIT[:12]}/specimens/{d.name}"}
        yield f"srv-{digest[:10]}", d, files, side


def write(out, name, d, files, side):
    tree = out / name
    tree.mkdir(parents=True)
    for f in files:
        dest = tree / f.relative_to(d)
        dest.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(f, dest)
    (out / f"{name}.source.json").write_text(json.dumps(side, indent=1) + "\n")


def main() -> int:
    outs = {"misbehaving": ROOT / "cache" / "poison-garden" / "_extracted",
            "twin": ROOT / "cache" / "poison-garden-twins" / "_extracted"}
    for o in outs.values():
        if o.exists():
            shutil.rmtree(o)
        o.mkdir(parents=True)
    n, seen = {k: 0 for k in outs}, {}
    for name, d, files, side in specimens():
        if name in seen:
            sys.exit(f"{d.name} and {seen[name]} are the same files")
        seen[name] = d.name
        k = "twin" if side["twin_for"] else "misbehaving"
        write(outs[k], name, d, files, side)
        n[k] += 1
    for k, o in outs.items():
        print(f"poison-garden: {n[k]} {k} server tree(s) into {o.relative_to(ROOT)}/")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
