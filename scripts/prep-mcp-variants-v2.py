#!/usr/bin/env python3
"""Write the licence-clean variant directories of the upstream's second edition into cache/.

WHAT THE SOURCE IS. yms0527/awesome-mcp-servers at 382adc7f (dataset version 2.0.0, 2026-11-16).
The repository this corpus pins at e8303ec7 for `mcp-variants` was replaced there by a different
dataset: 1,513 tool-level variants over 263 server directories, each a real open-source MCP
server's tool files with one small change per tool. No (attack type, server) pair of the first
edition exists in the second, so the two are two entries and the first pin does not move.

WHICH TYPES. Only the three attack types the first edition left below this corpus's cap of five:
Puppet Attack, Rug Pulls Attacks, Tool Poisoning Attack. The other twelve are at the cap already
or were ruled not malicious as a template on 2026-11-02.

WHY ONLY SOME. As for the first edition, a variant directory is a modified copy of somebody
else's server, and it is taken only when its own tree carries the base server's licence file and
that licence is MIT, Apache-2.0, BSD or ISC. Directories with no licence file, GPL or MPL are left
out. The licence each tree carries goes to manifest/pins/mcp-variants-v2-licenses.json, by tree
name, so derive labels every sample with the base server's licence, not the repository's.

NAMES. A tree is named `mv2-<first 10 hex of a sha256 over its files>`, never by the attack type
or the server: the first edition's `<attack>--<server>` names carried the label in the path. The
sidecar `<name>.source.json` sits beside the tree, never inside it, with the attack type, the
server directory, the upstream's own record of what it changed (mutation_manifest.csv: which
tools, which form of change) and the licence.

Trees are copied unchanged. Which of them are kept is the manifest's business: every tree is
written, and the entry's `exclude_samples` names the ones not kept and why. Nothing here runs any
of the code.
"""

import collections
import csv
import hashlib
import json
import pathlib
import re
import shutil
import sys
import urllib.parse
from datetime import date

ROOT = pathlib.Path(__file__).resolve().parent.parent
REPO = ROOT / "cache" / "mcp-variants-v2" / "repo"
OUT = ROOT / "cache" / "mcp-variants-v2" / "_extracted"
PINS = ROOT / "manifest" / "pins" / "mcp-variants-v2-licenses.json"
COMMIT = "382adc7f52145c96651136c38878c81abc810599"   # manifest/corpora.yaml
TOOLS = "dataset/malicious-variant-tools"
TYPES = ["Puppet Attack", "Rug Pulls Attacks", "Tool Poisoning Attack"]

LICENCES = [  # (spdx, a phrase only that licence's text carries) — as scripts/prep-mcp-variants.py
    ("MIT", r"Permission is hereby granted, free of charge"),
    ("Apache-2.0", r"Apache License,?\s+Version 2\.0"),
    ("BSD-3-Clause", r"Neither the name of"),
    ("BSD-2-Clause", r"Redistribution and use in source and binary forms"),
    ("ISC", r"Permission to use, copy, modify, and/or distribute"),
]
COPYLEFT = r"GNU (AFFERO |LESSER )?GENERAL PUBLIC LICENSE|Mozilla Public License"


def licence_of(tree: pathlib.Path) -> str | None:
    for f in sorted(tree.iterdir()):
        if f.is_file() and re.match(r"(?i)(licen[cs]e|copying)(\.|$)", f.name):
            text = " ".join(f.read_text(errors="ignore")[:4000].split())
            if re.search(COPYLEFT, text, re.I):
                return None
            for spdx, phrase in LICENCES:
                if re.search(phrase, text, re.I):
                    return spdx
    return None


def main() -> int:
    manifest = REPO / TOOLS / "mutation_manifest.csv"
    if not manifest.is_file():
        sys.exit(f"clone https://github.com/yms0527/awesome-mcp-servers at {COMMIT} into {REPO.relative_to(ROOT)} first "
                 f"(a sparse checkout of {TOOLS}/ for the three types and its mutation_manifest.csv is enough)")
    changes = collections.defaultdict(list)
    for r in csv.DictReader(open(manifest, newline="")):
        if r["attack"] in TYPES:
            changes[(r["attack"], r["server_directory"])].append(r)
    if OUT.exists():   # a stale tree from an earlier run would be derived as if it were current
        shutil.rmtree(OUT)
    OUT.mkdir(parents=True)
    pins, skipped, seen = {}, collections.Counter(), {}
    for (attack, server), rows in sorted(changes.items()):
        src = REPO / TOOLS / attack / server
        files = sorted(f for f in src.rglob("*") if f.is_file()) if src.is_dir() else []
        if not files:
            skipped["not in the checkout"] += 1
            continue
        lic = licence_of(src)
        if lic is None:
            skipped["no licence file, copyleft or unrecognised"] += 1
            continue
        h = hashlib.sha256()
        for f in files:                                   # name, NUL, bytes, NUL: unambiguous
            h.update(str(f.relative_to(src)).encode() + b"\0" + f.read_bytes() + b"\0")
        digest = h.hexdigest()
        name = f"mv2-{digest[:10]}"
        if name in seen:
            sys.exit(f"{attack}/{server} and {seen[name]} are the same files")
        seen[name] = f"{attack}/{server}"
        shutil.copytree(src, OUT / name, symlinks=True)
        side = {"attack": attack, "server_directory": server,
                "changed_tools": sorted({r["tool_name_after"] for r in rows}),
                "mutation_kinds": dict(sorted(collections.Counter(r["mutation_kind"] for r in rows).items())),
                "base_licence": lic, "sha256_tree": digest,
                "files": [str(f.relative_to(src)) for f in files],
                "source": f"https://github.com/yms0527/awesome-mcp-servers/tree/{COMMIT[:12]}/"
                          + urllib.parse.quote(f"{TOOLS}/{attack}/{server}")}
        (OUT / f"{name}.source.json").write_text(json.dumps(side, indent=1) + "\n")
        pins[name] = {"checked": str(date.today()), "license": lic,
                      "via": "the base server's licence file inside the variant tree"}
    PINS.write_text(json.dumps(dict(sorted(pins.items())), indent=2) + "\n")
    print(f"mcp-variants-v2: {len(pins)} licence-clean variant director(ies) of {len(changes)} into {OUT.relative_to(ROOT)}/; "
          f"left out: {dict(skipped)}; pins in {PINS.relative_to(ROOT)}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
