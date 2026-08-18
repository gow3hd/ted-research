"""Merge the git-tracked experiment declarations into passport.yaml.

WHY THIS EXISTS
---------------
`passport.yaml` is gitignored (.gitignore:7), so nothing in version control held the
`experiment_intake_declaration` and `experiment_provenance[]` blocks. When
`tools/zotero_to_passport.py` rebuilt the passport it wrote only `literature_corpus`,
silently deleting both -- and because the file is ignored, `git status` never showed
the loss. It was found by an independent audit on 2026-08-18, four days later.

`zotero_to_passport.py` now merges rather than overwrites, which closes the specific
hole. This script closes the general one: the declarations live in
`tools/experiment_declarations.yaml`, which IS tracked, and can be re-merged into a
passport that has lost them.

USAGE
-----
    python tools/merge_declarations.py                 # merge into ./passport.yaml
    python tools/merge_declarations.py --check         # report drift, write nothing
"""

import argparse
import os
import shutil
import sys

import yaml

HERE = os.path.dirname(os.path.abspath(__file__))
DECLS = os.path.join(HERE, "experiment_declarations.yaml")
OWNED = ("experiment_intake_declaration", "experiment_provenance")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--passport", default=os.path.join(HERE, os.pardir, "passport.yaml"))
    ap.add_argument("--check", action="store_true", help="report drift; write nothing")
    args = ap.parse_args()

    with open(DECLS, encoding="utf-8") as fh:
        decls = yaml.safe_load(fh)
    missing = [k for k in OWNED if k not in decls]
    if missing:
        sys.exit(f"ERROR: {DECLS} is missing {missing}")

    passport = {}
    if os.path.exists(args.passport):
        with open(args.passport, encoding="utf-8") as fh:
            passport = yaml.safe_load(fh) or {}
        if not isinstance(passport, dict):
            sys.exit(f"ERROR: {args.passport} is not a YAML mapping; refusing to overwrite.")

    drift = [k for k in OWNED if passport.get(k) != decls[k]]
    ids = [e.get("experiment_id") for e in decls["experiment_provenance"]]
    print(f"declarations: {len(ids)} experiments -- {', '.join(ids)}")
    print(f"literature_corpus entries in passport: {len(passport.get('literature_corpus', []))}")

    if not drift:
        print("passport already matches the tracked declarations; nothing to do.")
        return
    print(f"drift in: {', '.join(drift)}")
    if args.check:
        sys.exit(1)

    if os.path.exists(args.passport):
        shutil.copy2(args.passport, args.passport + ".pre-merge.bak")
        print(f"backed up -> {os.path.basename(args.passport)}.pre-merge.bak")
    for k in OWNED:
        passport[k] = decls[k]
    with open(args.passport, "w", encoding="utf-8") as fh:
        yaml.safe_dump(passport, fh, allow_unicode=True, sort_keys=True, width=100)
    print(f"merged into {args.passport}")
    print(f"top-level keys now: {', '.join(sorted(passport))}")


if __name__ == "__main__":
    main()
