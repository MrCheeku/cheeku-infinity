"""Bounded offline HTML extraction; performs no outbound requests."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit

MAX_HTML_BYTES = 5_000_000
MAX_URL_LENGTH = 4_096


def _validate_base(base_url):
    if not isinstance(base_url, str) or len(base_url) > MAX_URL_LENGTH or any(ord(c) < 32 for c in base_url):
        raise ValueError("Base URL must be a bounded, printable HTTP(S) URL.")
    try:
        parsed = urlsplit(base_url)
        _ = parsed.port
    except ValueError as exc:
        raise ValueError("Base URL is malformed.") from exc
    if parsed.scheme not in {"http", "https"} or not parsed.hostname or parsed.username or parsed.password:
        raise ValueError("Base URL must be absolute HTTP(S) without credentials.")
    return parsed


def normalize_link(base_url, href):
    _validate_base(base_url)
    if not isinstance(href, str) or len(href) > MAX_URL_LENGTH or any(ord(c) < 32 for c in href):
        return None
    try:
        target = urlsplit(urljoin(base_url, href.strip()))
        _ = target.port
    except ValueError:
        return None
    if target.scheme not in {"http", "https"} or not target.hostname or target.username or target.password:
        return None
    return urlunsplit((target.scheme.lower(), target.netloc.lower(), target.path or "/", target.query, ""))


class _Parser(HTMLParser):
    def __init__(self, base):
        super().__init__(convert_charrefs=True)
        self.base, self.title, self.text, self.links = base, [], [], []
        self.in_title, self.skip, self.active = False, 0, None

    def handle_starttag(self, tag, attrs):
        values = dict(attrs)
        if tag == "title":
            self.in_title = True
        if tag in {"script", "style", "noscript"}:
            self.skip += 1
        if tag == "a" and values.get("href"):
            url = normalize_link(self.base, values["href"])
            if url:
                self.links.append({"url": url, "text": ""})
                self.active = len(self.links) - 1

    def handle_endtag(self, tag):
        if tag == "a":
            self.active = None
        if tag == "title":
            self.in_title = False
        if tag in {"script", "style", "noscript"} and self.skip:
            self.skip -= 1

    def handle_data(self, data):
        value = " ".join(data.split())
        if not value:
            return
        if self.in_title:
            self.title.append(value)
        if not self.skip:
            self.text.append(value)
            if self.active is not None:
                link = self.links[self.active]
                link["text"] = (link["text"] + " " + value).strip()


def extract_html(html, base_url):
    if not isinstance(html, str):
        raise TypeError("html must be a string.")
    if len(html.encode("utf-8")) > MAX_HTML_BYTES:
        raise ValueError(f"HTML exceeds the {MAX_HTML_BYTES}-byte limit.")
    _validate_base(base_url)
    parser = _Parser(base_url)
    parser.feed(html)
    parser.close()
    unique, seen = [], set()
    for link in parser.links:
        if link["url"] not in seen:
            seen.add(link["url"])
            unique.append(link)
    return {"title": " ".join(parser.title), "text": " ".join(parser.text), "links": unique}
