#!/usr/bin/env python3
"""Deterministic half of the research agent. Standard library only.

  fetch.py collect [--days 7]   gather arXiv (ARXIV_CATS) + Hugging Face papers
  fetch.py abstracts ID [ID..]  print abstracts for shortlisted papers
  fetch.py text ID              save one paper's full text (PDF if no HTML)
"""
import argparse, json, os, re, sys, time
import urllib.error, urllib.parse, urllib.request
import xml.etree.ElementTree as ET
from datetime import datetime, timedelta, timezone
from html.parser import HTMLParser
from pathlib import Path

DATA = Path(os.getenv("RA_DATA", Path(__file__).resolve().parent.parent / "data"))
ARXIV_API = os.getenv("RA_ARXIV_API", "https://export.arxiv.org/api/query")
ARXIV_WEB = os.getenv("RA_ARXIV_WEB", "https://arxiv.org")
HF_API = os.getenv("RA_HF_API", "https://huggingface.co/api/daily_papers")
DELAY = float(os.getenv("RA_DELAY", "3"))  # arXiv asks for 1 request per 3 s
PAGE = 500
# cs.AI plus language, retrieval, multi-agent, ML, vision, systems/power, graphics/CAD, engineering
ARXIV_CATS = os.getenv("RA_ARXIV_CATS",
                       "cs.AI cs.CL cs.IR cs.MA cs.LG cs.CV eess.SY cs.GR cs.CE").split()
NS = {"a": "http://www.w3.org/2005/Atom",
      "o": "http://a9.com/-/spec/opensearch/1.1/",
      "x": "http://arxiv.org/schemas/atom"}
ID_RE = re.compile(r"^\d{4}\.\d{4,5}$")


def warn(msg):
    print(f"WARNING: {msg}", file=sys.stderr)


def get(url, tries=4):
    req = urllib.request.Request(url, headers={"User-Agent": "personal-research-agent/0.1"})
    for i in range(tries):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
        time.sleep(DELAY * 2 ** i)


def clean(s):
    return " ".join((s or "").split())


def base_id(s):
    return re.sub(r"v\d+$", "", s.strip().rsplit("/", 1)[-1])


def parse_arxiv(xml):
    root = ET.fromstring(xml)
    total = int(root.findtext("o:totalResults", "0", NS))
    papers = []
    for e in root.findall("a:entry", NS):
        prim = e.find("x:primary_category", NS)
        papers.append({
            "id": base_id(e.findtext("a:id", "", NS)),
            "title": clean(e.findtext("a:title", "", NS)),
            "abstract": clean(e.findtext("a:summary", "", NS)),
            "authors": [clean(a.findtext("a:name", "", NS)) for a in e.findall("a:author", NS)],
            "published": e.findtext("a:published", "", NS)[:10],
            "category": prim.get("term") if prim is not None else "",
            "upvotes": 0, "sources": ["arxiv"]})
    return total, papers


def fetch_arxiv(start, end):
    cats = " OR ".join(f"cat:{c}" for c in ARXIV_CATS)
    q = f"({cats}) AND submittedDate:[{start:%Y%m%d%H%M} TO {end:%Y%m%d%H%M}]"
    out, offset, total, empties = [], 0, None, 0
    while total is None or offset < total:
        url = ARXIV_API + "?" + urllib.parse.urlencode({
            "search_query": q, "start": offset, "max_results": PAGE,
            "sortBy": "submittedDate", "sortOrder": "descending"})
        n, page = parse_arxiv(get(url))
        total = max(total or 0, n)
        if not page:  # the API sometimes returns an empty page mid-result
            empties += 1
            if empties > 3 or total == 0:
                break
        else:
            empties = 0
            out += page
            offset += len(page)
        time.sleep(DELAY)
    if total == 0:
        warn("arXiv returned zero papers for this window")
    elif len(out) < total:
        warn(f"arXiv incomplete: got {len(out)} of {total}")
    return out


def fetch_hf(start, end):
    out, day, failed = [], start.date(), []
    while day <= end.date():
        try:
            for row in json.loads(get(f"{HF_API}?date={day}&limit=100")):
                p = row.get("paper", row)
                out.append({
                    "id": base_id(p["id"]), "title": clean(p.get("title")),
                    "abstract": clean(p.get("summary")),
                    "authors": [a.get("name", "") for a in p.get("authors", [])],
                    "published": (p.get("publishedAt") or "")[:10], "category": "",
                    "upvotes": p.get("upvotes") or 0, "sources": ["hf"]})
        except Exception as e:
            failed.append(f"{day} ({e})")
        day += timedelta(days=1)
    if failed:
        warn("Hugging Face days missing: " + ", ".join(failed))
    return out


def merge(papers):
    seen = {}
    for p in papers:
        old = seen.get(p["id"])
        if not old:
            seen[p["id"]] = dict(p, sources=list(p["sources"]))
            continue
        old["sources"] = sorted(set(old["sources"]) | set(p["sources"]))
        old["upvotes"] = max(old["upvotes"], p["upvotes"])
        for k in ("abstract", "category", "published", "authors"):
            old[k] = old[k] or p[k]
    return sorted(seen.values(), key=lambda p: (-p["upvotes"], p["id"]))


def collect(days):
    end = datetime.now(timezone.utc)
    start = end - timedelta(days=days)
    papers = []
    for name, fn in (("arXiv", fetch_arxiv), ("Hugging Face", fetch_hf)):
        try:
            got = fn(start, end)
            print(f"{name}: {len(got)} papers")
            papers += got
        except Exception as e:
            warn(f"{name} failed: {e}")
    if not papers:
        sys.exit("ERROR: no papers from any source; check network access")
    papers = merge(papers)
    DATA.mkdir(parents=True, exist_ok=True)
    (DATA / "papers.json").write_text(json.dumps(papers, ensure_ascii=False, indent=1))
    (DATA / "titles.tsv").write_text("id\tupvotes\tcategory\ttitle\n" + "".join(
        f"{p['id']}\t{p['upvotes']}\t{p['category']}\t{p['title']}\n" for p in papers))
    print(f"{len(papers)} unique -> {DATA/'titles.tsv'}")


def abstracts(ids):
    papers = {p["id"]: p for p in json.loads((DATA / "papers.json").read_text())}
    for i in map(base_id, ids):
        p = papers.get(i)
        if not p:
            warn(f"{i} not in papers.json")
            continue
        who = ", ".join(p["authors"][:4]) + (" et al." if len(p["authors"]) > 4 else "")
        print(f"## {i} | {p['title']}\n{who} | {p['published']} | {p['upvotes']} upvotes\n{p['abstract']}\n")


class PaperText(HTMLParser):
    """Plain text from arXiv HTML. Keeps LaTeX for maths, drops the bibliography."""
    VOID = {"br", "img", "hr", "meta", "link", "input", "col", "wbr", "source", "area", "base", "embed", "track"}
    BLOCK = {"p", "div", "section", "h1", "h2", "h3", "h4", "h5", "h6", "li", "tr", "figcaption"}

    def __init__(self):
        super().__init__()
        self.out, self.skip_tag, self.depth = [], None, 0

    def handle_starttag(self, tag, attrs):
        if self.skip_tag:
            self.depth += tag == self.skip_tag
            return
        a = dict(attrs)
        if tag == "math":
            self.out.append(f" ${a.get('alttext') or ''}$ ")
        if tag in ("math", "script", "style", "nav", "svg") or (
                "ltx_bibliography" in (a.get("class") or "") and tag not in self.VOID):
            self.skip_tag, self.depth = tag, 1
        elif tag in self.BLOCK:
            self.out.append("\n" + ("#" * int(tag[1]) + " " if re.match(r"h\d", tag) else ""))
        elif tag in ("td", "th"):
            self.out.append(" | ")

    def handle_endtag(self, tag):
        if self.skip_tag == tag:
            self.depth -= 1
            if not self.depth:
                self.skip_tag = None

    def handle_data(self, d):
        if not self.skip_tag:
            self.out.append(re.sub(r"\s+", " ", d))

    def text(self):
        lines = (" ".join(l.split()) for l in "".join(self.out).split("\n"))
        return "\n".join(l for l in lines if l and not re.fullmatch(r"[#|\s]+", l))


def text(pid):
    pid = base_id(pid)
    if not ID_RE.match(pid):
        sys.exit(f"ERROR: not an arXiv ID: {pid}")
    DATA.mkdir(parents=True, exist_ok=True)
    try:
        p = PaperText()
        p.feed(get(f"{ARXIV_WEB}/html/{pid}").decode("utf-8", "replace"))
        body = p.text()
        if len(body) > 5000:
            f = DATA / f"{pid}.txt"
            f.write_text(body)
            print(f"{f} ({len(body)} chars)")
            return
    except urllib.error.HTTPError as e:
        if e.code != 404:
            raise
    time.sleep(DELAY)
    f = DATA / f"{pid}.pdf"
    f.write_bytes(get(f"{ARXIV_WEB}/pdf/{pid}"))
    print(f"{f} (no HTML version; read the PDF)")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = ap.add_subparsers(dest="cmd", required=True)
    sub.add_parser("collect").add_argument("--days", type=int, default=7)
    sub.add_parser("abstracts").add_argument("ids", nargs="+")
    sub.add_parser("text").add_argument("id")
    a = ap.parse_args()
    if a.cmd == "collect":
        collect(a.days)
    elif a.cmd == "abstracts":
        abstracts(a.ids)
    else:
        text(a.id)
