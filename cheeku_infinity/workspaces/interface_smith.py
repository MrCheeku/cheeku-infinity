"""Static HTML accessibility heuristic scanner."""
from html.parser import HTMLParser

class _Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.issues, self.ids, self.labels, self.controls, self.headings = [], set(), set(), [], []
    def handle_starttag(self, tag, attrs):
        a = {k: v or "" for k, v in attrs}; ident = a.get("id", "")
        if ident and ident in self.ids: self.issues.append({"rule": "duplicate-id", "message": f"Duplicate id: {ident}"})
        if ident: self.ids.add(ident)
        if tag == "label" and a.get("for"): self.labels.add(a["for"])
        if tag == "img" and "alt" not in a: self.issues.append({"rule": "image-alt", "message": "Image missing alt."})
        if tag in {"input", "select", "textarea"} and a.get("type") != "hidden": self.controls.append(a)
        if tag in {"h1","h2","h3","h4","h5","h6"}: self.headings.append(int(tag[1]))
        if tag == "a" and not a.get("href"): self.issues.append({"rule": "link-purpose", "message": "Anchor missing href."})
    def finish(self):
        for c in self.controls:
            if not (c.get("aria-label") or c.get("aria-labelledby") or (c.get("id") and c["id"] in self.labels)):
                self.issues.append({"rule": "form-label", "message": "Form control has no label."})
        previous = 0
        for level in self.headings:
            if previous and level > previous+1:
                self.issues.append({"rule": "heading-order", "message": f"Heading jumps from h{previous} to h{level}."})
            previous = level
        return self.issues

def audit_html(html):
    parser = _Audit(); parser.feed(html); parser.close()
    issues = parser.finish()
    return {"passed": not issues, "issue_count": len(issues), "issues": issues}
