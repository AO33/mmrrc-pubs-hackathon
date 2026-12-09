"""NCBI E-utilities access: PubMed, PubMed Central (PMC) and citation links.

Why both databases: PubMed indexes titles, abstracts and MeSH terms; PMC
indexes the *full text* of ~10 million articles, which is the only place a
stock number or RRID is ever written.

Set ``NCBI_API_KEY`` to raise the rate limit from 3 to 10 requests per second,
and ``NCBI_EMAIL`` to a contact address. NCBI asks automated clients for both a
tool name and an address, and throttles traffic that gives neither more harshly;
a full harvest is tens of thousands of requests. Neither is committed here.
"""

from __future__ import annotations

import json
import os
import re

from lxml import etree

from . import http
from .store import Store, fetch_through

EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
ESEARCH_MAX = 9999


def _params(**extra) -> dict:
    params = {"tool": "strainmech"}
    if os.environ.get("NCBI_EMAIL"):
        params["email"] = os.environ["NCBI_EMAIL"]
    if os.environ.get("NCBI_API_KEY"):
        params["api_key"] = os.environ["NCBI_API_KEY"]
    params.update(extra)
    return params


# ------------------------------------------------------------------ query terms


def tokens(text: str) -> list[str]:
    return [t for t in re.split(r"[^0-9A-Za-z]+", text.lower()) if t]


def pubmed_tiab(alias: str) -> str:
    """Title/abstract clause for one name.

    Multi-word names use a zero-distance proximity search, which matches the
    words side by side even when PubMed has no phrase-index entry for them
    (most strain names are not in the phrase index).
    """
    parts = tokens(alias)
    if len(parts) == 1:
        return f"{parts[0]}[tiab]"
    return f'"{" ".join(parts)}"[tiab:~0]'


def pmc_body(alias: str) -> str:
    """Body-text clause for one name (the reference list is not searched)."""
    return f'"{alias}"[body]'


def pmc_guarded(phrase: str, requires: list[str]) -> str:
    """Body-text clause for an ambiguous spelling, kept only alongside context words.

    PMC splits "5×FAD" into the words "5" and "FAD", which also match "Figure
    5. FAD-binding domain". Each entry of ``requires`` is a set of alternative
    words ("amyloid|alzheimer"); all sets must be present in the body text.
    """
    guards = ["(" + " OR ".join(f"{w}[body]" for w in group.split("|")) + ")" for group in requires]
    return "(" + " AND ".join([f'"{phrase}"[body]'] + guards) + ")"


def pubmed_guarded(phrase: str, requires: list[str]) -> str:
    """Title/abstract counterpart of :func:`pmc_guarded`."""
    guards = ["(" + " OR ".join(f"{w}[tiab]" for w in group.split("|")) + ")" for group in requires]
    return "(" + " AND ".join([pubmed_tiab(phrase)] + guards) + ")"


def any_of(clauses: list[str]) -> str:
    return "(" + " OR ".join(clauses) + ")"


# ---------------------------------------------------------------------- esearch


def esearch_count(db: str, term: str) -> int:
    data = http.get_json(EUTILS + "esearch.fcgi", _params(db=db, term=term, retmode="json", retmax=0))
    return int(data["esearchresult"].get("count", 0))


def esearch(db: str, term: str) -> list[str]:
    """All record identifiers matching ``term``.

    One request returns at most 9,999 identifiers; larger result sets are
    split by publication year.
    """
    data = http.get_json(
        EUTILS + "esearch.fcgi", _params(db=db, term=term, retmode="json", retmax=ESEARCH_MAX)
    )["esearchresult"]
    total = int(data.get("count", 0))
    ids = list(data.get("idlist", []))
    if total <= len(ids):
        return ids
    seen: set[str] = set()
    out: list[str] = []
    for year in range(1990, 2028):
        part = http.get_json(
            EUTILS + "esearch.fcgi",
            _params(db=db, term=f"({term}) AND {year}[pdat]", retmode="json", retmax=ESEARCH_MAX),
        )["esearchresult"].get("idlist", [])
        for i in part:
            if i not in seen:
                seen.add(i)
                out.append(i)
    for i in ids:  # records with no usable publication year
        if i not in seen:
            seen.add(i)
            out.append(i)
    return out


def _batches(items: list[str], size: int):
    for i in range(0, len(items), size):
        yield items[i : i + size]


# --------------------------------------------------------------------- esummary


def _pmc_summary_chunk(chunk: list[str]) -> dict:
    data = http.get_json(
        EUTILS + "esummary.fcgi", _params(db="pmc", id=",".join(chunk), retmode="json"), cache=False
    ).get("result", {})
    return parse_pmc_summaries(data)


def parse_pmc_summaries(data: dict) -> dict:
    out = {}
    for uid in data.get("uids", []):
        r = data[uid]
        ids = {a.get("idtype"): a.get("value") for a in r.get("articleids", [])}
        authors = [a.get("name", "") for a in r.get("authors", [])]
        year = re.search(r"(19|20)\d\d", r.get("pubdate", "") or r.get("epubdate", "") or "")
        out[str(uid)] = {
            "pmid": str(ids.get("pmid") or "").strip() if str(ids.get("pmid") or "0") != "0" else "",
            "pmcid": ids.get("pmcid") or f"PMC{uid}",
            "doi": ids.get("doi") or "",
            "title": _clean(r.get("title", "")),
            "authors": ", ".join(authors),
            "journal": r.get("source", ""),
            "year": year.group(0) if year else "",
        }
    return out


def pmc_summaries(pmc_uids: list[str]) -> list[dict]:
    """Bibliographic summary for PMC records (search results are PMC uids)."""
    uids = [str(u) for u in pmc_uids]
    found = fetch_through(Store("pmc_summary"), uids, _pmc_summary_chunk, 200)
    return [found[u] for u in uids if found.get(u)]


# ----------------------------------------------------------------------- efetch


def _clean(text: str) -> str:
    return re.sub(r"\s+", " ", text or "").strip()


def _text(node) -> str:
    return _clean("".join(node.itertext())) if node is not None else ""


def parse_pubmed_xml(xml: str) -> list[dict]:
    root = etree.fromstring(xml.encode("utf-8"), parser=etree.XMLParser(recover=True, huge_tree=True))
    out = []
    for art in root.iter("PubmedArticle"):
        cit = art.find("MedlineCitation")
        article = cit.find("Article")
        pmid = _text(cit.find("PMID"))
        sections = []
        for node in article.findall("Abstract/AbstractText"):
            label = node.get("Label")
            body = _text(node)
            if body:
                sections.append({"label": label or "", "text": body})
        abstract = " ".join((f"{s['label']}: " if s["label"] else "") + s["text"] for s in sections)
        journal = _text(article.find("Journal/ISOAbbreviation")) or _text(article.find("Journal/Title"))
        year = _text(article.find("Journal/JournalIssue/PubDate/Year"))
        if not year:
            match = re.search(r"(19|20)\d\d", _text(article.find("Journal/JournalIssue/PubDate/MedlineDate")))
            year = match.group(0) if match else ""
        authors = []
        for a in article.findall("AuthorList/Author"):
            last, init = _text(a.find("LastName")), _text(a.find("Initials"))
            name = f"{last} {init}".strip() or _text(a.find("CollectiveName"))
            if name:
                authors.append(name)
        mesh, mesh_major = [], []
        for heading in cit.findall("MeshHeadingList/MeshHeading"):
            desc = heading.find("DescriptorName")
            name = _text(desc)
            mesh.append(name)
            major = desc.get("MajorTopicYN") == "Y" or any(
                q.get("MajorTopicYN") == "Y" for q in heading.findall("QualifierName")
            )
            if major:
                mesh_major.append(name)
        pub_types = [_text(p) for p in article.findall("PublicationTypeList/PublicationType")]
        ids = {i.get("IdType"): _text(i) for i in art.findall("PubmedData/ArticleIdList/ArticleId")}
        keywords = [_text(k) for k in cit.findall("KeywordList/Keyword")]
        out.append(
            {
                "pmid": pmid,
                "pmcid": ids.get("pmc", ""),
                "doi": ids.get("doi", ""),
                "title": _text(article.find("ArticleTitle")),
                "authors": ", ".join(authors),
                "journal": journal,
                "year": year,
                "pub_types": "; ".join(pub_types),
                "mesh": mesh,
                "mesh_major": mesh_major,
                "keywords": keywords,
                "abstract": abstract,
                "abstract_sections": sections,
            }
        )
    return out


def _pubmed_chunk(chunk: list[str]) -> dict:
    xml = http.get(EUTILS + "efetch.fcgi", _params(db="pubmed", id=",".join(chunk), retmode="xml"), cache=False)
    return {r["pmid"]: r for r in parse_pubmed_xml(xml)}


def pubmed_records(pmids: list[str]) -> list[dict]:
    """Full PubMed records: title, abstract, MeSH, publication types."""
    wanted = sorted({str(p) for p in pmids if p}, key=int)
    found = fetch_through(Store("pubmed"), wanted, _pubmed_chunk, 200)
    return [found[p] for p in wanted if found.get(p)]


def parse_pmc_articles(xml: str) -> dict:
    out = {}
    for match in re.finditer(r"<article[\s>].*?</article>", xml or "", flags=re.S):
        block = match.group(0)
        pmcid = re.search(r'<article-id pub-id-type="pmc(?:id)?">\s*(?:PMC)?(\d+)\s*</article-id>', block)
        if pmcid:
            out[f"PMC{pmcid.group(1)}"] = plain_text(block) if re.search(r"<body[\s>]", block) else None
    return out


def _pmc_chunk(chunk: list[str]) -> dict:
    numeric = ",".join(p.replace("PMC", "") for p in chunk)
    xml = http.get(EUTILS + "efetch.fcgi", _params(db="pmc", id=numeric, retmode="xml"), timeout=240, cache=False)
    return parse_pmc_articles(xml)


def pmc_fulltexts(pmcids: list[str], batch: int = 8) -> dict[str, str | None]:
    """Plain body text for PMC articles; ``None`` where the XML is withheld.

    Some publishers allow reading in PMC but not XML download; for those the
    response carries the front matter only and the article cannot be checked.
    """
    wanted = sorted({p for p in pmcids if p})
    return fetch_through(Store("pmc_fulltext"), wanted, _pmc_chunk, batch)


def plain_text(jats: str) -> str:
    """Article text with markup removed; the reference list is dropped."""
    body = re.sub(r"<ref-list.*?</ref-list>", " ", jats, flags=re.S)
    inline = "xref|sup|sub|italic|bold|ext-link|named-content|styled-content|sc|underline"
    body = re.sub(rf"</?(?:{inline})\b[^>]*>", "", body)
    body = re.sub(r"<[^>]+>", " ", body)
    body = body.replace("&#x000a0;", " ").replace("&#160;", " ").replace("&amp;", "&")
    return re.sub(r"\s+", " ", body)


# ------------------------------------------------------------------------ elink


def parse_citedin(data: dict) -> dict:
    counts = {}
    for linkset in data.get("linksets", []):
        pmid = str(linkset.get("ids", [""])[0])
        links = linkset.get("linksetdbs", [])
        counts[pmid] = len(links[0].get("links", [])) if links else 0
    return counts


def _citedin_chunk(chunk: list[str]) -> dict:
    params = _params(dbfrom="pubmed", linkname="pubmed_pubmed_citedin", retmode="json")
    url = http.build_url(EUTILS + "elink.fcgi", params) + "".join(f"&id={p}" for p in chunk)
    return parse_citedin(json.loads(http.get(url, timeout=240, cache=False)))


def cited_in_pmc(pmids: list[str]) -> dict[str, int]:
    """Number of PMC articles citing each PubMed record.

    This is the count behind PubMed's "Cited by" list. It undercounts total
    citations (only citing articles deposited in PMC are seen) but is a
    consistent ranking signal across the corpus.
    """
    wanted = sorted({str(p) for p in pmids if p}, key=int)
    found = fetch_through(Store("citedin"), wanted, _citedin_chunk, 100)
    return {p: (found.get(p) or 0) for p in wanted}
