#!/usr/bin/env python3
"""
Structured literature search and coverage check for the LAF review (Section 2.2).

What it does
------------
1. Runs the five keyword groups of Table 1 against OpenAlex (title and abstract)
   and arXiv (title and abstract, categories cs.LG, cs.CL, cs.AI), limited to
   works published up to 30 September 2026, and records how many records each
   query returns.
2. Matches every reference cited in the manuscript to its OpenAlex record (by
   DOI, otherwise by title), downloads its title and abstract once, and checks
   whether each keyword group matches them (one light request per reference).
   This gives the coverage figure reported in Section 2.2.
3. For every reference cited as an arXiv preprint, lists any journal or
   conference version that OpenAlex knows about, so the bibliography can cite
   the published version.

Nothing needs installing: it uses only the Python standard library and two free,
open APIs. No login or library subscription is needed.

How to run (from the project folder, the one containing main.tex)
-----------------------------------------------------------------
    python scripts/run_literature_search.py --email you@desu.edu --api-key YOUR_KEY

Since February 2026 OpenAlex requires a free API key: create an account at
openalex.org and copy the key from https://openalex.org/settings/api . The key
can also be set in the environment variable OPENALEX_API_KEY. The key is never
written to the output files.

The e-mail is only sent to OpenAlex, as their documentation asks, so that the
script uses their faster "polite" service. A run takes about 5 to 10 minutes.
If the connection drops, just run the same command again: answers already
received are saved in search_output/cache.json, so it resumes where it stopped.

You need main.aux (it lists the cited keys). It is created when the paper is
compiled. In Overleaf: Recompile, then "Logs and output files" -> "Other logs and
files" -> download main.aux into the project folder.

Output (folder search_output/)
------------------------------
    search_log.json         date of the run, exact queries, record counts
    coverage.csv            each cited work, its OpenAlex match, and which groups retrieve it
    published_versions.csv  preprints in the bibliography that now have a published version
    summary.txt             the numbers to put into Section 2.2, with a ready sentence
"""
from __future__ import annotations

import argparse
import csv
import datetime as dt
import difflib
import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

END_DATE = "2026-09-30"

# Table 1 keyword groups. OpenAlex stems words itself, so no wildcards are used.
GROUPS = {
    "G1 Reviews and taxonomies":
        '("generative AI" OR "generative artificial intelligence" OR "foundation model" '
        'OR "large language model") AND (review OR survey OR taxonomy OR framework)',
    "G2 Layer-defining techniques":
        '("attention mechanism" OR transformer OR "state space model" OR '
        '"self-supervised" OR "diffusion model") AND (review OR survey)',
    "G3 Upper layers":
        '("retrieval-augmented generation" OR RLHF OR "preference optimization" OR '
        '"reasoning model" OR "tool use" OR "multimodal large language model" OR '
        '"vision-language-action" OR "LLM agent" OR "agentic AI")',
    "G4 Scaling":
        '("scaling law" OR "compute-optimal") AND ("language model" OR transformer)',
    "G5 Limitations":
        '(hallucination OR calibration OR "benchmark contamination" OR "prompt injection" OR '
        '"chain-of-thought faithfulness" OR "data centre electricity" OR "data center electricity") '
        'AND ("language model" OR "AI system")',
}

# The same groups in arXiv API syntax (fields ti/abs; AND, OR, quoted phrases).
def arxiv_query(q: str) -> str:
    def term(t: str) -> str:
        t = t.strip()
        return f"(ti:{t} OR abs:{t})"
    # turn every quoted phrase or bare word into a ti/abs pair, keep AND/OR/parentheses
    tokens = re.findall(r'"[^"]+"|\(|\)|AND|OR|[^\s()]+', q)
    out = []
    for tok in tokens:
        if tok in ("(", ")", "AND", "OR"):
            out.append(tok)
        else:
            out.append(term(tok))
    core = " ".join(out)
    return f"({core}) AND (cat:cs.LG OR cat:cs.CL OR cat:cs.AI)"


UA = "LAF-review-search/1.0 (mailto:{email})"
API_KEY = ""


CACHE: dict = {}
CACHE_FILE: Path | None = None


def load_cache(path: Path) -> None:
    global CACHE, CACHE_FILE
    CACHE_FILE = path
    if path.exists():
        try:
            CACHE = json.loads(path.read_text())
        except Exception:
            CACHE = {}


def save_cache() -> None:
    if CACHE_FILE:
        CACHE_FILE.write_text(json.dumps(CACHE))


def get(url: str, email: str, tries: int = 8) -> bytes:
    """Fetch a URL, retrying on dropped connections; answers are cached so a rerun resumes."""
    ckey = re.sub(r"[&?]api_key=[^&]*", "", url)
    if ckey in CACHE:
        return CACHE[ckey].encode("utf-8")
    req = urllib.request.Request(url, headers={"User-Agent": UA.format(email=email)})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            CACHE[ckey] = data.decode("utf-8")
            if len(CACHE) % 25 == 0:
                save_cache()
            return data
        except urllib.error.HTTPError as e:
            if e.code == 429 and "openalex" in url and i >= 2:
                save_cache()
                sys.exit("\nOpenAlex says the daily allowance is used up (429).\n"
                         + ("Get a free API key at https://openalex.org/settings/api and run again with\n"
                            "  --api-key YOUR_KEY\n" if not API_KEY else
                            "Your key's free daily budget is used up; run the same command again tomorrow.\n")
                         + "Progress so far is saved, so the next run continues where this one stopped.")
            if e.code in (403, 429, 500, 502, 503, 504) and i < tries - 1:
                wait = min(120, 5 * 2 ** i)
                print(f"   server said {e.code} ({e.reason}); waiting {wait} s")
                time.sleep(wait)
                continue
            raise
        except (urllib.error.URLError, ConnectionError, TimeoutError, OSError) as e:
            if "CERTIFICATE_VERIFY_FAILED" in str(e):
                sys.exit("Python cannot verify secure connections. On a Mac, run:\n"
                         "  open \"/Applications/Python 3.13/Install Certificates.command\"\n"
                         "then run this script again.")
            if i < tries - 1:
                wait = min(60, 3 * 2 ** i)
                print(f"   connection problem ({e.__class__.__name__}); retrying in {wait} s")
                time.sleep(wait)
                continue
            raise
    raise RuntimeError("unreachable")


def openalex(params: dict, email: str) -> dict:
    params = dict(params, mailto=email)
    if API_KEY:
        params["api_key"] = API_KEY
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(params)
    time.sleep(0.12)  # stay well under 10 requests per second
    return json.loads(get(url, email))


def openalex_count(query: str, email: str, extra_filter: str = "") -> int:
    f = f"title_and_abstract.search:{query},to_publication_date:{END_DATE}"
    if extra_filter:
        f += "," + extra_filter
    return openalex({"filter": f, "per-page": 1, "select": "id"}, email)["meta"]["count"]


def arxiv_count(query: str, email: str) -> int:
    q = f"{arxiv_query(query)} AND submittedDate:[199101010000 TO {END_DATE.replace('-', '')}2359]"
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode(
        {"search_query": q, "start": 0, "max_results": 1})
    time.sleep(3.1)  # arXiv asks for one request every 3 seconds
    root = ET.fromstring(get(url, email))
    ns = {"os": "http://a9.com/-/spec/opensearch/1.1/"}
    return int(root.find("os:totalResults", ns).text)


def norm(t: str) -> str:
    t = re.sub(r"[{}\\$]", "", t.lower())
    return re.sub(r"[^a-z0-9 ]+", " ", t).strip()


def read_bib(bib_path: Path, aux_path: Path) -> list[dict]:
    cited = set()
    for line in aux_path.read_text(encoding="utf-8", errors="ignore").splitlines():
        m = re.match(r"\\citation\{(.+)\}", line)
        if m:
            cited.update(k.strip() for k in m.group(1).split(","))
    out = []
    for m in re.finditer(r"@(\w+)\{([^,]+),(.*?)\n\}", bib_path.read_text(encoding="utf-8"), re.S):
        typ, key, body = m.group(1).lower(), m.group(2).strip(), m.group(3)
        if key not in cited:
            continue
        def field(name):
            f = re.search(name + r"\s*=\s*\{(.+?)\}\s*,?\s*\n", body, re.S)
            return re.sub(r"\s+", " ", f.group(1)).strip() if f else ""
        out.append(dict(key=key, type=typ, title=field("title"), year=field("year"),
                        doi=field("doi"), journal=field("journal"), eprint=field("eprint")))
    return out


def match_work(ref: dict, email: str) -> dict | None:
    sel = "id,doi,title,publication_year,primary_location,locations,abstract_inverted_index"
    if ref["doi"]:
        r = openalex({"filter": f"doi:{ref['doi']}", "select": sel}, email)
        if r["results"]:
            return r["results"][0]
    title = norm(ref["title"])
    if not title:
        return None
    r = openalex({"filter": f"title.search:{title[:200]}", "per-page": 5, "select": sel}, email)
    best, score = None, 0.0
    for w in r["results"]:
        s = difflib.SequenceMatcher(None, title, norm(w.get("title") or "")).ratio()
        if s > score:
            best, score = w, s
    return best if score >= 0.85 else None



def abstract_text(work: dict) -> str:
    inv = work.get("abstract_inverted_index") or {}
    pos = {}
    for word, idxs in inv.items():
        for i in idxs:
            pos[i] = word
    return " ".join(pos[i] for i in sorted(pos))


def _norm_text(t: str) -> str:
    t = t.lower().replace("-", " ")
    return " " + re.sub(r"[^a-z0-9 ]+", " ", t) + " "


def _term_regex(term: str) -> str:
    words = _norm_text(term.strip('"')).split()
    # allow a plural ending on each word, as OpenAlex's stemming does
    return r"\b" + r"\s+".join(re.escape(w) + r"(s|es)?" for w in words) + r"\b"


def local_match(query: str, text: str) -> bool:
    """Evaluate a keyword group of the form (a OR b ...) AND (c OR d ...) on text."""
    t = _norm_text(text)
    for part in re.split(r"\)\s+AND\s+\(|\s+AND\s+", query.strip()):
        terms = [x.strip(" ()") for x in re.split(r"\s+OR\s+", part)]
        if not any(re.search(_term_regex(term), t) for term in terms if term):
            return False
    return True


def published_versions(work: dict) -> list[str]:
    found = []
    for loc in work.get("locations") or []:
        src = loc.get("source") or {}
        name = src.get("display_name") or ""
        typ = src.get("type") or ""
        if typ in ("journal", "conference") and "arxiv" not in name.lower():
            found.append(f"{name} ({typ})")
    return sorted(set(found))


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--email", required=True, help="your e-mail (sent to OpenAlex only)")
    ap.add_argument("--api-key", default=os.environ.get("OPENALEX_API_KEY", ""),
                    help="free OpenAlex API key (openalex.org/settings/api); required since Feb 2026")
    ap.add_argument("--bib", default="references.bib")
    ap.add_argument("--aux", default="main.aux")
    ap.add_argument("--out", default="search_output")
    a = ap.parse_args()
    global API_KEY
    API_KEY = a.api_key.strip()
    if not API_KEY:
        print("Note: no OpenAlex API key given. Without one the daily allowance is very small;\n"
              "get a free key at https://openalex.org/settings/api and add --api-key YOUR_KEY\n")
    out = Path(a.out)
    out.mkdir(exist_ok=True)
    run_date = dt.date.today().isoformat()
    load_cache(out / "cache.json")

    print(f"Run date {run_date}; publication cut-off {END_DATE}\n")
    print("1/3 Counting records per keyword group")
    log = {"run_date": run_date, "cutoff": END_DATE, "groups": {}}
    for name, q in GROUPS.items():
        n_oa = openalex_count(q, a.email)
        try:
            n_ax = arxiv_count(q, a.email)
        except Exception as e:  # arXiv is optional
            n_ax, _ = None, print(f"   arXiv count failed for {name}: {e}")
        log["groups"][name] = {"openalex_query": q, "openalex_records": n_oa,
                               "arxiv_query": arxiv_query(q), "arxiv_records": n_ax}
        print(f"   {name}: OpenAlex {n_oa:,}  arXiv {n_ax if n_ax is not None else 'n/a'}")
    (out / "search_log.json").write_text(json.dumps(log, indent=2))

    print("\n2/3 Matching cited works to OpenAlex and checking coverage")
    refs = read_bib(Path(a.bib), Path(a.aux))
    rows, pub_rows = [], []
    for i, ref in enumerate(refs, 1):
        try:
            w = match_work(ref, a.email)
        except Exception as e:  # keep going; the reference is reported as unmatched
            print(f"   could not look up {ref['key']}: {e}")
            w = None
        row = dict(key=ref["key"], year=ref["year"], title=ref["title"],
                   openalex_id=(w or {}).get("id", ""), matched=bool(w),
                   has_abstract=int(bool(w and w.get("abstract_inverted_index"))))
        hit_any = False
        text = ((w or {}).get("title") or "") + " " + (abstract_text(w) if w else "")
        for name, q in GROUPS.items():
            hit = bool(w) and local_match(q, text)
            row[name.split()[0]] = int(hit)
            hit_any |= hit
        row["retrieved_by_any_group"] = int(hit_any)
        rows.append(row)
        if w and ref["journal"].lower() == "arxiv preprint":
            pv = published_versions(w)
            if pv:
                pub_rows.append(dict(key=ref["key"], title=ref["title"], published_in="; ".join(pv),
                                     doi=w.get("doi") or ""))
        if i % 20 == 0:
            print(f"   {i}/{len(refs)}")
            save_cache()
    with open(out / "coverage.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=list(rows[0].keys()))
        wr.writeheader()
        wr.writerows(rows)

    print("\n3/3 Looking for published versions of preprints")
    with open(out / "published_versions.csv", "w", newline="", encoding="utf-8") as f:
        wr = csv.DictWriter(f, fieldnames=["key", "title", "published_in", "doi"])
        wr.writeheader()
        wr.writerows(pub_rows)

    n = len(rows)
    matched = sum(r["matched"] for r in rows)
    hits = sum(r["retrieved_by_any_group"] for r in rows)
    recent = [r for r in rows if r["year"].isdigit() and int(r["year"]) >= 2017]
    hits_recent = sum(r["retrieved_by_any_group"] for r in recent)
    total_oa = sum(g["openalex_records"] for g in log["groups"].values())
    summary = f"""Search run on {run_date} (publication cut-off {END_DATE})

Records per group (OpenAlex / arXiv):
""" + "\n".join(f"  {k}: {v['openalex_records']:,} / {v['arxiv_records']}" for k, v in log["groups"].items()) + f"""
  Sum over groups (OpenAlex, before removing overlap): {total_oa:,}

Cited works: {n}; matched to an OpenAlex record: {matched}; with an abstract in OpenAlex: {sum(r['has_abstract'] for r in rows)}
(Coverage = the work's OpenAlex title and abstract contain the keyword group, checked locally with
 the same terms; works without an abstract in OpenAlex are checked on the title only.)
Retrieved by at least one group: {hits} of {n} ({100*hits/n:.0f}%)
  of which works published 2017 or later: {hits_recent} of {len(recent)} ({100*hits_recent/max(1,len(recent)):.0f}%)
Preprints with a published version found: {len(pub_rows)} (see published_versions.csv)

Sentence for Section 2.2 (check the numbers, then paste):
  A structured search of OpenAlex and arXiv with these query groups, run on {run_date} and
  limited to works published by {END_DATE}, returned between {min(v['openalex_records'] for v in log['groups'].values()):,}
  and {max(v['openalex_records'] for v in log['groups'].values()):,} OpenAlex records per group. It retrieved {hits} of
  the {n} cited works ({100*hits/n:.0f}%), and {hits_recent} of the {len(recent)} published since 2017.
"""
    (out / "summary.txt").write_text(summary)
    save_cache()
    print("\n" + summary)
    print(f"Files written to {out}/ . Send me search_output/ and I will update Section 2.2.")


if __name__ == "__main__":
    try:
        main()
    except KeyboardInterrupt:
        sys.exit(1)
