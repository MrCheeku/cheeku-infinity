"""Offline HTML extraction; no outbound requests."""
from html.parser import HTMLParser
from urllib.parse import urljoin, urlsplit, urlunsplit

def normalize_link(base_url, href):
    base = urlsplit(base_url)
    if base.scheme not in {"http", "https"} or not base.hostname:
        raise ValueError("Base URL must be absolute HTTP(S).")
    target = urlsplit(urljoin(base_url, href.strip()))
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
        if tag == "title": self.in_title = True
        if tag in {"script", "style", "noscript"}: self.skip += 1
        if tag == "a" and values.get("href"):
            url = normalize_link(self.base, values["href"])
            if url:
                self.links.append({"url": url, "text": ""}); self.active = len(self.links)-1
    def handle_endtag(self, tag):
        if tag == "a": self.active = None
        if tag == "title": self.in_title = False
        if tag in {"script", "style", "noscript"} and self.skip: self.skip -= 1
    def handle_data(self, data):
        value = " ".join(data.split())
        if not value: return
        if self.in_title: self.title.append(value)
        if not self.skip:
            self.text.append(value)
            if self.active is not None:
                link = self.links[self.active]
                link["text"] = (link["text"] + " " + value).strip()

def extract_html(html, base_url):
    parser = _Parser(base_url); parser.feed(html); parser.close()
    unique, seen = [], set()
    for link in parser.links:
        if link["url"] not in seen: seen.add(link["url"]); unique.append(link)
    return {"title": " ".join(parser.title), "text": " ".join(parser.text), "links": unique}
