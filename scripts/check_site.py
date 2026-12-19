from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit

SITE = Path(__file__).resolve().parents[1] / "site"


class LandingPage(HTMLParser):
    def __init__(self):
        super().__init__()
        self.references = []
        self.has_heading = False

    def handle_starttag(self, tag, attrs):
        self.has_heading |= tag == "h1"
        self.references.extend(
            value for name, value in attrs if name in {"href", "src"} and value
        )


page = LandingPage()
page.feed((SITE / "index.html").read_text(encoding="utf-8"))
if not page.has_heading:
    raise SystemExit("index.html: missing h1")

errors = []
for reference in page.references:
    url = urlsplit(reference)
    if url.scheme or url.netloc or not url.path:
        continue
    path = unquote(url.path)
    target = (SITE / path).resolve()
    if not target.is_relative_to(SITE):
        errors.append(f"{reference}: use a relative URL within the Pages site")
        continue
    if target.is_dir():
        target = target / "index.html"
    if not target.is_file():
        errors.append(f"{reference}: local file is missing")

if errors:
    raise SystemExit("\n".join(errors))
print("Landing page and local resources are ready")
