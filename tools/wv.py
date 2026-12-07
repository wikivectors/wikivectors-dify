"""Small WikiVectors API client and text formatting shared by the tools."""

from typing import Any
from urllib.parse import quote

import requests

BASE_URL = "https://wikivectors.com"
USER_AGENT = "wikivectors-dify/0.1.0 (+https://wikivectors.com)"
TIMEOUT = 30


class WikiVectorsError(Exception):
    """An error the API returned, with its code and a plain message."""

    def __init__(self, code: str, message: str):
        super().__init__(message)
        self.code = code


def call(api_key: str, method: str, path: str, body: dict | None = None) -> dict:
    """One API call. Raises WikiVectorsError with the API's own message on failure.
    The key goes only in the Authorization header, never in an error message."""
    if not api_key:
        raise WikiVectorsError("missing_api_key", "Add your WikiVectors API key in the plugin settings.")
    try:
        r = requests.request(
            method,
            BASE_URL + path,
            json=body,
            headers={"Authorization": "Bearer " + api_key, "User-Agent": USER_AGENT},
            timeout=TIMEOUT,
        )
    except requests.RequestException as e:
        raise WikiVectorsError("network", f"Could not reach WikiVectors: {type(e).__name__}") from None
    try:
        data = r.json()
    except ValueError:
        data = None
    if r.status_code >= 400 or not isinstance(data, dict):
        err = (data or {}).get("error") if isinstance(data, dict) else None
        if isinstance(err, dict):
            raise WikiVectorsError(err.get("code") or "error", err.get("message") or f"HTTP {r.status_code}")
        raise WikiVectorsError("http_" + str(r.status_code), f"WikiVectors answered HTTP {r.status_code}.")
    return data


def search(api_key: str, query: str, limit: int | None = None, max_age_days: int | None = None) -> dict:
    body: dict[str, Any] = {"query": query}
    if limit:
        body["limit"] = max(1, min(20, int(limit)))
    if max_age_days:
        body["max_age_days"] = int(max_age_days)
    return call(api_key, "POST", "/v1/search", body)


def answer(api_key: str, query: str) -> dict:
    return call(api_key, "POST", "/v1/answer", {"query": query})


def page(api_key: str, title: str, full: bool = False) -> dict:
    body: dict[str, Any] = {"titles": [title]}
    if full:
        body["full"] = True
    return call(api_key, "POST", "/v1/pages", body)


def facts(api_key: str, title: str) -> dict:
    return call(api_key, "GET", "/v1/pages/" + quote(title, safe="") + "/facts")


def _source(h: dict) -> str:
    link = h.get("permalink") or h.get("url") or ""
    return f"Source: {link} ({h.get('license') or 'CC BY-SA 4.0'})"


def format_search(data: dict) -> str:
    hits = data.get("results") or []
    if not hits:
        return "No Wikipedia paragraphs matched."
    out = []
    for i, h in enumerate(hits, 1):
        head = h.get("title") or ""
        if h.get("section"):
            head += " > " + h["section"]
        out.append(f"[{i}] {head}\n{h.get('text') or ''}\n{_source(h)}")
    return "\n\n".join(out)


def format_answer(data: dict) -> str:
    if not data.get("answered"):
        why = data.get("no_answer_reason") or "Wikipedia does not seem to cover this."
        return f"No answer. {why}"
    out = [data.get("detail") or data.get("answer") or ""]
    srcs = data.get("sources") or []
    if srcs:
        out.append("Sources:")
        for s in srcs:
            out.append(f"[{s.get('ref')}] {s.get('title')}: {s.get('permalink') or s.get('url')}")
    return "\n".join(out)


def format_page(data: dict) -> str:
    pages = data.get("pages") or []
    if not pages or not pages[0].get("found"):
        q = pages[0].get("query") if pages else ""
        return f"No Wikipedia page found for \"{q}\"."
    p = pages[0]
    out = [p.get("title") or ""]
    if p.get("description"):
        out.append(p["description"])
    out.append("")
    passages = p.get("passages")
    if passages:
        section = ""
        for x in passages:
            if (x.get("section") or "") != section:
                section = x.get("section") or ""
                out.append(f"## {section}")
            out.append(x.get("text") or "")
            out.append("")
    else:
        out.append(p.get("text") or "")
        out.append("")
    out.append(_source(p))
    return "\n".join(out)


def format_facts(data: dict) -> str:
    if not data.get("found"):
        return f"No Wikipedia page found for \"{data.get('query') or ''}\"."
    box = data.get("infobox") or {}
    rows = box.get("facts") or []
    if not rows:
        return f"{data.get('title')} has no infobox facts."
    out = [f"{data.get('title')} ({box.get('type') or 'infobox'})"]
    for f in rows:
        label = f.get("label") or ""
        if f.get("section"):
            label = f"{f['section']} / {label}"
        out.append(f"- {label}: {f.get('value') or ''}")
    out.append(_source(data))
    return "\n".join(out)
