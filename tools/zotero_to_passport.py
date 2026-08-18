#!/usr/bin/env python3
"""Build an ARS Material Passport literature_corpus[] from a Zotero BetterBibTeX JSON export.

Why this exists: ARS ships scripts/adapters/zotero.py, but it requires a top-level
JSON array (Better CSL JSON) while only BetterBibTeX JSON carries attachment paths,
which the schema needs for source_pointer. Neither Zotero export satisfies both, so
this reads BetterBibTeX JSON directly. Per the adapter README, custom adapters set
obtained_via: other.

Usage (from project root, after exporting Zotero -> BetterBibTeX JSON):
    python tools/zotero_to_passport.py

Then validate:
    python "%USERPROFILE%\\.claude\\plugins\\cache\\academic-research-skills\\academic-research-skills\\3.19.0\\scripts\\check_literature_corpus_schema.py" --passport passport.yaml --rejection-log rejection_log.yaml
"""
import argparse
import datetime
import json
import os
import re
import urllib.parse

import yaml

ADAPTER_NAME = "zotero_bbt_custom.py"
ADAPTER_VERSION = "1.0.0"


def year_of(value):
    match = re.search(r"(1[89]\d{2}|20\d{2})", str(value))
    return int(match.group(1)) if match else None


def to_file_uri(path):
    path = path.replace("\\", "/")
    if re.match(r"^[A-Za-z]:/", path):
        path = "/" + path
    return "file://" + urllib.parse.quote(path)


def creator_name(creator):
    return {
        key: val
        for key, val in (
            ("family", creator.get("lastName") or creator.get("name")),
            ("given", creator.get("firstName")),
        )
        if val
    }


def build(items, now):
    corpus, rejected = [], []
    for item in items:
        citation_key = item.get("citationKey")
        year = year_of(item.get("date", ""))
        title = item.get("title")
        creators = item.get("creators") or []

        authors = [creator_name(c) for c in creators if c.get("creatorType") == "author"]
        if not authors:  # fall back to editors/contributors rather than dropping the item
            authors = [creator_name(c) for c in creators]

        source_pointer = next(
            (to_file_uri(a["path"]) for a in item.get("attachments", []) if a.get("path")),
            None,
        )
        if not source_pointer:
            doi = item.get("DOI")
            source_pointer = item.get("url") or (f"https://doi.org/{doi}" if doi else None)

        missing = [
            name
            for name, val in (
                ("citation_key", citation_key),
                ("authors", authors),
                ("year", year),
                ("title", title),
                ("source_pointer", source_pointer),
            )
            if not val
        ]
        if missing:
            rejected.append(
                {
                    "source": citation_key or title or "?",
                    "reason": "missing_required_field",
                    "missing_fields": missing,
                    "raw": str(title)[:200],
                }
            )
            continue

        corpus.append(
            {
                "adapter_name": ADAPTER_NAME,
                "adapter_version": ADAPTER_VERSION,
                "authors": authors,
                "citation_key": citation_key,
                "obtained_at": now,
                "obtained_via": "other",
                "source_pointer": source_pointer,
                "title": title,
                "venue_type": "unknown",
                "venue_type_provenance": "unknown",
                "year": year,
            }
        )

    corpus.sort(key=lambda entry: entry["citation_key"])
    return corpus, rejected


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", default="References/zotero.json")
    parser.add_argument("--passport", default="passport.yaml")
    parser.add_argument("--rejection-log", default="rejection_log.yaml")
    args = parser.parse_args()

    with open(args.input, encoding="utf-8") as handle:
        data = json.load(handle)

    if not isinstance(data, dict) or "items" not in data:
        raise SystemExit(
            "ERROR: expected a BetterBibTeX JSON export (a dict with an 'items' key). "
            "In Zotero: File -> Export Library -> Format: BetterBibTeX JSON."
        )

    now = datetime.datetime.now(datetime.timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    corpus, rejected = build(data["items"], now)

    # MERGE, never replace. The passport also carries experiment_intake_declaration and
    # experiment_provenance[], which this adapter does not own. An earlier version of this
    # script dumped only literature_corpus and silently destroyed them on every rebuild
    # (found by independent audit 2026-08-18). Read first, update one key, write back.
    existing = {}
    if os.path.exists(args.passport):
        with open(args.passport, encoding="utf-8") as handle:
            existing = yaml.safe_load(handle) or {}
        if not isinstance(existing, dict):
            raise SystemExit(f"ERROR: {args.passport} is not a YAML mapping; refusing to overwrite.")
        preserved = [k for k in existing if k != "literature_corpus"]
        if preserved:
            print(f"preserving existing passport keys: {', '.join(sorted(preserved))}")

    existing["literature_corpus"] = corpus

    with open(args.passport, "w", encoding="utf-8") as handle:
        yaml.safe_dump(existing, handle, allow_unicode=True, sort_keys=True)

    with open(args.rejection_log, "w", encoding="utf-8") as handle:
        yaml.safe_dump(
            {
                "adapter_name": ADAPTER_NAME,
                "adapter_version": ADAPTER_VERSION,
                "generated_at": now,
                "input_source": args.input,
                "rejected": rejected,
            },
            handle,
            allow_unicode=True,
            sort_keys=True,
        )

    print(f"accepted: {len(corpus)}   rejected: {len(rejected)}")
    for entry in rejected:
        print("  REJECTED:", entry["source"], entry["missing_fields"])


if __name__ == "__main__":
    main()
