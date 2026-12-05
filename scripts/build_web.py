"""Build the web version of the CV from the RenderCV YAML (single source of truth).

Usage: python scripts/build_web.py CV_YAML TEMPLATE OUTPUT_HTML [--pdf FILE] [--noindex]
"""

import argparse
import datetime
import re
from pathlib import Path

import yaml
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup, escape

MONTHS = ["Jan", "Feb", "Mar", "Apr", "May", "Jun",
          "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]


def inline_markdown(text) -> Markup:
    """Escape HTML, then render the Markdown subset used in the YAML: bold, italic, links."""
    html = str(escape(str(text)))
    html = re.sub(r"\[([^\]]+)\]\(([^)\s]+)\)", r'<a href="\2">\1</a>', html)
    html = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", html)
    html = re.sub(r"(?<!\*)\*(?!\s)(.+?)(?<!\s)\*(?!\*)", r"<em>\1</em>", html)
    return Markup(html)


def format_date(value) -> str:
    """'2025-07' -> 'Jul 2025', 2009 -> '2009', 'present' -> 'Present'."""
    if value is None:
        return ""
    text = str(value)
    if text.lower() == "present":
        return "Present"
    match = re.fullmatch(r"(\d{4})-(\d{2})(?:-\d{2})?", text)
    if match:
        return f"{MONTHS[int(match.group(2)) - 1]} {match.group(1)}"
    return text


def date_range(entry: dict) -> str:
    if entry.get("date"):
        return format_date(entry["date"])
    start, end = format_date(entry.get("start_date")), format_date(entry.get("end_date"))
    return f"{start} – {end}" if start and end else start or end


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("cv_yaml")
    parser.add_argument("template")
    parser.add_argument("output")
    parser.add_argument("--pdf", help="File name of the PDF to link from the page")
    parser.add_argument("--noindex", action="store_true", help="Ask search engines not to index the page")
    args = parser.parse_args()

    data = yaml.safe_load(Path(args.cv_yaml).read_text(encoding="utf-8"))
    template_path = Path(args.template)
    env = Environment(loader=FileSystemLoader(template_path.parent),
                      autoescape=select_autoescape(["html", "j2"]))
    env.filters["md"] = inline_markdown
    env.filters["date_range"] = date_range

    cv = data["cv"]
    links = []
    for network in cv.get("social_networks") or []:
        if network["network"] == "LinkedIn":
            links.append(("LinkedIn", f"https://www.linkedin.com/in/{network['username']}/"))
        elif network["network"] == "GitHub":
            links.append(("GitHub", f"https://github.com/{network['username']}"))

    html = env.get_template(template_path.name).render(
        cv=cv,
        sections=cv.get("sections", {}),
        links=links,
        pdf=args.pdf,
        noindex=args.noindex,
        updated=datetime.date.today().strftime("%B %Y"),
    )
    Path(args.output).parent.mkdir(parents=True, exist_ok=True)
    Path(args.output).write_text(html, encoding="utf-8")


if __name__ == "__main__":
    main()
