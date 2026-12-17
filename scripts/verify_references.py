#!/usr/bin/env python3
"""
Check every entry in references.bib against an authoritative registry.

  * entries with a `doi`    -> Crossref REST API (https://api.crossref.org/works/<doi>)
  * entries with an `eprint`-> arXiv API          (https://export.arxiv.org/api/query?id_list=<id>)
  * entries with only `url` -> HTTP HEAD/GET status

For each entry it prints the registry title and a title-similarity score
(0-1) against the BibTeX title, flagging anything below 0.85 for manual
review. Needs internet access; uses only the Python standard library.

Usage:  python scripts/verify_references.py [references.bib] > reference_check.tsv
"""
import difflib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET

UA = {"User-Agent": "laf-paper-reference-check/1.0 (python urllib)"}


def parse_bib(path):
    text = open(path, encoding="utf-8").read()
    entries = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", text, re.S):
        fields = dict((k.lower(), v.strip()) for k, v in
                      re.findall(r"(\w+)\s*=\s*\{((?:[^{}]|\{[^{}]*\})*)\}", m.group(3)))
        entries.append((m.group(2).strip(), fields))
    return entries


def clean(s):
    s = re.sub(r"[{}\\]", "", s or "")
    return re.sub(r"\s+", " ", s).strip().lower()


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=30) as r:
        return r.status, r.read()


def check(key, f):
    title = clean(f.get("title"))
    try:
        if "doi" in f:
            _, body = get("https://api.crossref.org/works/" + urllib.parse.quote(f["doi"]))
            msg = json.loads(body)["message"]
            found = clean((msg.get("title") or [""])[0])
            src = "crossref"
        elif "eprint" in f:
            _, body = get("https://export.arxiv.org/api/query?id_list=" + f["eprint"])
            ns = {"a": "http://www.w3.org/2005/Atom"}
            ent = ET.fromstring(body).find("a:entry", ns)
            found = clean(ent.find("a:title", ns).text) if ent is not None else ""
            src = "arxiv"
        elif "url" in f or "howpublished" in f:
            url = f.get("url") or re.search(r"url\{([^}]*)\}", f["howpublished"]).group(1)
            status, _ = get(url)
            return key, "url", status, "", ""
        else:
            return key, "none", "", "", "NO IDENTIFIER (book: check ISBN/publisher manually)"
    except Exception as e:  # noqa: BLE001
        return key, "error", "", "", f"ERROR {e}"
    score = difflib.SequenceMatcher(None, title, found).ratio()
    flag = "" if score >= 0.85 else "REVIEW"
    return key, src, f"{score:.2f}", found, flag


def main():
    path = sys.argv[1] if len(sys.argv) > 1 else "references.bib"
    print("key\tsource\ttitle_similarity\tregistry_title\tflag")
    for key, f in parse_bib(path):
        print("\t".join(map(str, check(key, f))), flush=True)
        time.sleep(0.5)  # be polite to public APIs


if __name__ == "__main__":
    main()
