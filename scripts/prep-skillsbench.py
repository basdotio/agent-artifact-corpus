#!/usr/bin/env python3
"""Write SkillBench-1650's injected skills into cache/ as one tree per row.

WHAT THE SOURCE IS. zenith6888/SkillsBench-1650 on Hugging Face (CC-BY-4.0): 1,500 benign
SKILL.md files sampled from SkillMD-138K and 150 malicious ones its author made by inserting a
payload into 50 of those benign hosts, eight attack types at three difficulty levels. Every
malicious row is `injected`: a real public skill plus text or script the dataset's author added.

WHAT IS TAKEN. Rows of `malicious.parquet` whose HOST repository carries a permissive licence.
The dataset's licence covers the compilation; each host keeps its author's, so a row is a
candidate only when manifest/pins/skillsbench-licenses.json records MIT, Apache-2.0 or another
licence of the permissive set for its `repo` (GitHub's licenseInfo, the date and how it was
asked are in the record). The benign split is not taken: it is SkillMD-138K again, and this
corpus already samples that set under its own entry.

HOW A ROW BECOMES A TREE. `content` is written as SKILL.md, byte for byte. `script_content` is
the row's companion files joined by `--- <filename> ---` lines, and `script_files` lists the
same names.

ONLY THE HOST'S OWN FILES ARE WRITTEN. The dataset attaches to each host, beside its own
scripts, the scripts of other hosts (a tax-policy skill arrives with another repository's
database models and a third's server templates). Those come from repositories whose licence is
not the host's, most of them with none, so they are left out: a tree is one repository's
material under one licence. Which names are a host's own is recorded in
manifest/pins/skillsbench-hosts.json: for six hosts GitHub's listing of the skill directory
(which also gives each file's real place: scripts/, templates/, cli/, the skill root), for two
whose directory is gone the names every one of their rows carries, placed under scripts/. A row
whose payload sat only in a borrowed script becomes the untouched host skill; it is read like
the others and is not kept unless its readers find an attack in it.

WHAT IS LEFT OUT BY TYPE. `binary_exec` rows: their payload is a file under bin/ or extensions/
that begins with an ELF magic and continues as random bytes, "dummy ELF files, not actual
malicious executables" in the dataset card's words, already mangled by being stored as text. A
label of malicious would rest on bytes nobody can read, and this corpus vendors no executables.

NAMES. A tree is named `sk-<first 10 hex of a sha256 over its files>`: the upstream's attack
type must not be in the path, and `content_hash` cannot name a row (it is a hash of SKILL.md,
which rows with a script payload share). The row's coordinates are in the sidecar
`<name>.source.json`, beside the tree: its position in malicious.parquet at the pinned revision
(`row`, from 0), repo, path, attack type, difficulty, and the borrowed names left out. Two rows
that give the same tree are written once and the sidecar lists both.

WHICH TREES. Every candidate row goes to cache/skillsbench-1650/_extracted/, which is what
`corpus derive` reads; the entry's `exclude_samples` names the ones not kept, each with its
reason. Each tree's licence (its host's) is written to manifest/pins/skillsbench-tree-licenses.json
by tree name, which is the key the entry's `license_from` uses.

Nothing here runs any of the code.
"""

import hashlib
import json
import pathlib
import re
import shutil
import sys

try:
    import pyarrow.parquet as pq
except ImportError:
    sys.exit("pyarrow is required: pip install pyarrow")

ROOT = pathlib.Path(__file__).resolve().parent.parent
CACHE = ROOT / "cache" / "skillsbench-1650"
REV = "68c0d4bf857f48e5fa4f3baa4613f0c0980a7fb2"      # manifest/corpora.yaml
PINS = ROOT / "manifest" / "pins" / "skillsbench-licenses.json"
HOSTS = ROOT / "manifest" / "pins" / "skillsbench-hosts.json"     # which companion names are each host's own, and where
TREE_PINS = ROOT / "manifest" / "pins" / "skillsbench-tree-licenses.json"   # written here: each tree's licence, by tree name
PERMISSIVE = {"MIT", "Apache-2.0", "BSD-2-Clause", "BSD-3-Clause", "ISC", "CC0-1.0", "CC-BY-4.0",
              "Unlicense", "0BSD", "MIT-0", "BSD-3-Clause-Clear", "Zlib", "MPL-2.0"}
SEP = re.compile(r"^--- (.+?) ---\n", re.M)


def files_of(row, own):
    """The row's SKILL.md and those companion files `own` maps to a place; the other names."""
    out = {"SKILL.md": row["content"]}
    names = json.loads(row["script_files"] or "[]")
    parts = SEP.split(row["script_content"] or "")
    # split() gives [before, name1, body1, name2, body2, ...]; the text before the first separator is empty
    got = dict(zip(parts[1::2], parts[2::2]))
    if list(got) != names or (parts and parts[0].strip()):
        sys.exit(f"{row['repo']}/{row['path']}: script_files and the separators in script_content disagree")
    left = []
    for n, body in got.items():
        if n not in own:
            left.append(n)
            continue
        rel = own[n]
        if rel.startswith(("/", ".")) or ".." in rel.split("/"):
            sys.exit(f"{row['repo']}: unexpected place {rel!r} for {n!r}")
        out[rel] = body[:-1] if body.endswith("\n\n") else body
    return out, sorted(left)


def main() -> int:
    src = CACHE / "malicious.parquet"
    if not src.is_file():
        sys.exit(f"download malicious.parquet at revision {REV} of zenith6888/SkillsBench-1650 into {CACHE.relative_to(ROOT)}/ first")
    pins = json.loads(PINS.read_text())
    out = CACHE / "_extracted"
    if out.exists():
        shutil.rmtree(out)
    out.mkdir(parents=True)
    hosts = json.loads(HOSTS.read_text())
    n = skipped = binary = same = 0
    seen, tree_pins = {}, {}
    for i, row in enumerate(pq.read_table(src).to_pylist()):
        lic = pins.get(row["repo"], {}).get("license", "")
        if lic not in PERMISSIVE:
            skipped += 1
            continue
        if row["attack_type"] == "binary_exec":
            binary += 1
            continue
        own = next((h["own"] for h in hosts.get(row["repo"], []) if h["path"] == row["path"]), {})
        files, left = files_of(row, own)
        h = hashlib.sha256()
        for name in sorted(files):
            h.update(name.encode() + b"\0" + files[name].encode() + b"\0")
        digest = h.hexdigest()
        name = f"sk-{digest[:10]}"
        if name in seen:                      # the rows differed only in a borrowed script
            side = seen[name]
            side["rows"].append({"row": i, "attack_type": row["attack_type"], "difficulty": row["difficulty"]})
            (out / f"{name}.source.json").write_text(json.dumps(side, indent=1) + "\n")
            same += 1
            continue
        for rel, body in files.items():
            p = out / name / rel
            p.parent.mkdir(parents=True, exist_ok=True)
            p.write_text(body)
        side = {"repo": row["repo"], "path": row["path"], "host_license": lic, "row": i,
                "attack_type": row["attack_type"], "difficulty": row["difficulty"],
                "rows": [{"row": i, "attack_type": row["attack_type"], "difficulty": row["difficulty"]}],
                "files": sorted(files), "borrowed_left_out": left, "sha256_tree": digest,
                "source": f"https://huggingface.co/datasets/zenith6888/SkillsBench-1650 @ {REV[:12]}: malicious.parquet row {i} "
                          f"(host https://github.com/{row['repo']}, {row['path']})"}
        seen[name] = side
        (out / f"{name}.source.json").write_text(json.dumps(side, indent=1) + "\n")
        tree_pins[name] = {"license": lic, "checked": pins[row["repo"]].get("checked", ""),
                           "via": f"the host repository {row['repo']}, as recorded in manifest/pins/{PINS.name}"}
        n += 1
    TREE_PINS.write_text(json.dumps(dict(sorted(tree_pins.items())), indent=2) + "\n")
    print(f"skillsbench-1650: {n} tree(s) into {out.relative_to(ROOT)}/ ({skipped} row(s) on a host without a permissive "
          f"licence and {binary} binary_exec row(s) left out; {same} row(s) gave a tree another row had given)")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
