#!/usr/bin/env python3
"""Static safety checks for the offline synthetic Accessibility demo."""
from html.parser import HTMLParser
from pathlib import Path
import sys

class DemoParser(HTMLParser):
    def __init__(self):
        super().__init__()
        self.tags = []
        self.inputs = []
        self.external_refs = []
        self.forms = []
        self.buttons = []
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        self.tags.append(tag)
        if tag == "input":
            self.inputs.append(attrs.get("type", "").lower())
        if tag == "form":
            self.forms.append(attrs)
        if tag == "button":
            self.buttons.append(attrs)
        for key in ("src", "href", "action", "formaction"):
            value = attrs.get(key, "")
            if value and (value.startswith("http:") or value.startswith("https:") or value.startswith("//")):
                self.external_refs.append((tag, key, value))

path = Path(sys.argv[1] if len(sys.argv) > 1 else "test-fixtures/accessibility-demo.html")
html = path.read_text(encoding="utf-8")
parser = DemoParser()
parser.feed(html)
lower = html.lower()
assert "demo only" in lower, "fixture must be clearly marked DEMO ONLY"
assert parser.inputs.count("radio") >= 2, "radio controls are required"
assert parser.inputs.count("checkbox") >= 2, "checkbox controls are required"
assert "text" in parser.inputs, "text input is required"
assert parser.forms == [], "demo must not contain a form capable of submission"
assert not parser.external_refs, f"external network references are forbidden: {parser.external_refs}"
assert all(button.get("type") == "button" for button in parser.buttons), "all buttons must be non-submit buttons"
for forbidden in ("fetch(", "xmlhttprequest", "sendbeacon", "websocket(", "action="):
    assert forbidden not in lower, f"network or submit behavior is forbidden: {forbidden}"
print("PASS: offline demo contains accessible controls and no network or submission path")
