"""Bounded static HTML accessibility heuristic scanner."""
from html.parser import HTMLParser

MAX_HTML_BYTES = 2_000_000
MAX_ELEMENTS = 50_000


class _Audit(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.issues, self.ids, self.labels, self.controls, self.headings = [], set(), set(), [], []
        self.labelled_by = []
        self.elements = 0

    def _issue(self, rule, message):
        self.issues.append({"rule": rule, "message": message})

    def handle_starttag(self, tag, attrs):
        self.elements += 1
        if self.elements > MAX_ELEMENTS:
            raise ValueError(f"HTML exceeds the {MAX_ELEMENTS}-element limit.")
        values = {key: value or "" for key, value in attrs}
        ident = values.get("id", "")
        if ident and ident in self.ids:
            self._issue("duplicate-id", f"Duplicate id: {ident}")
        if ident:
            self.ids.add(ident)
        if tag == "label" and values.get("for"):
            self.labels.add(values["for"])
        if tag == "img" and "alt" not in values:
            self._issue("image-alt", "Image missing alt.")
        if tag in {"input", "select", "textarea"} and values.get("type") != "hidden":
            self.controls.append(values)
        if tag in {"h1", "h2", "h3", "h4", "h5", "h6"}:
            self.headings.append(int(tag[1]))
        if tag == "a" and not values.get("href"):
            self._issue("link-purpose", "Anchor missing href.")

    def finish(self):
        for control in self.controls:
            has_direct_label = bool(
                control.get("aria-label")
                or (control.get("id") and control["id"] in self.labels)
            )
            references = control.get("aria-labelledby", "").split()
            has_reference_label = bool(references) and all(item in self.ids for item in references)
            if not (has_direct_label or has_reference_label):
                self._issue("form-label", "Form control has no valid accessible label.")
        previous = 0
        for level in self.headings:
            if previous and level > previous + 1:
                self._issue("heading-order", f"Heading jumps from h{previous} to h{level}.")
            previous = level
        return self.issues


def audit_html(html):
    if not isinstance(html, str):
        raise TypeError("html must be a string.")
    if len(html.encode("utf-8")) > MAX_HTML_BYTES:
        raise ValueError(f"HTML exceeds the {MAX_HTML_BYTES}-byte limit.")
    parser = _Audit()
    parser.feed(html)
    parser.close()
    issues = parser.finish()
    return {"passed": not issues, "issue_count": len(issues), "issues": issues}
