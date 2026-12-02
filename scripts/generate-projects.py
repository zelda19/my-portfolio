"""Regenerate the marked homepage and archive sections from data/projects.json."""

import argparse
from html import escape
import json
from pathlib import Path
import re


ROOT = Path(__file__).resolve().parents[1]
CATEGORIES = {
    "software": "Software",
    "automation": "Automation",
    "web-development": "Web development",
    "infrastructure": "Infrastructure",
    "systems-administration": "Systems administration",
    "game-development": "Game development",
    "experiments": "Experiments",
}


def local_file(relative):
    path = ROOT / relative
    if path.resolve() != path or not path.is_file():
        raise ValueError(f"Expected a regular local file: {relative}")
    return path


def load_projects():
    projects = json.loads(local_file("data/projects.json").read_text(encoding="utf-8"))
    if not isinstance(projects, list) or not all(isinstance(p, dict) for p in projects):
        raise ValueError("Inventory must be a list of projects")
    ids, repos = set(), set()
    for p in projects:
        slug = p["id"]
        repo = p["repo"]
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug) or slug in ids:
            raise ValueError(f"Invalid or duplicate project ID: {slug}")
        if not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_-]*", repo) or repo.lower() in repos:
            raise ValueError(f"Invalid or duplicate public repo: {repo}")
        ids.add(slug)
        repos.add(repo.lower())
        if not p["categories"] or set(p["categories"]) - CATEGORIES.keys():
            raise ValueError(f"Invalid categories for {slug}")
        if p.get("image") is True:
            if slug != "ame-docs":
                raise ValueError("Only the cleared Ame Docs image is allowed")
            local_file("assets/ame-docs.png")
    return projects


def card(p, number=None):
    featured = number is not None
    heading = "h3" if featured else "h2"
    status = f"{number:02} / " if featured else ""
    attrs = "" if featured else (
        f' id="{escape(p["id"])}" data-categories="{escape(" ".join(p["categories"]))}"'
    )
    lines = [
        f'<article class="project"{attrs}>',
        '    <header class="project__header">',
        f'        <{heading} class="project__title">{escape(p["name"])}</{heading}>',
        f'        <p class="project__status">{status}{escape(p["status"])}</p>',
        '    </header>',
        '    <div class="project__group">',
        f'        <p>{escape(p["description"])}</p>',
    ]
    if "result" in p:
        label = escape(p.get("resultLabel", "Demonstrated"))
        lines.append(f'        <p><strong>{label}:</strong> {escape(p["result"])}</p>')
    lines += ['    </div>', '    <div class="project__group">']
    if "implementation" in p:
        lines.append(f'        <p>{escape(p["implementation"])}</p>')
    lines += [f'        <p class="project__stack">{escape(p["stack"])}</p>', '    </div>']
    if p.get("image") is True:
        lines.append('    <img class="project__image" src="assets/ame-docs.png" width="1899" height="1010" alt="Ame Docs showing a sample memo with review and export controls" loading="lazy">')
    label = escape(p.get("link", f'{p["name"]} repository'))
    lines += [
        f'    <a class="project__link" href="https://github.com/zelda19/{escape(p["repo"])}">{label} <span aria-hidden="true">↗</span></a>',
        '</article>',
    ]
    return "\n".join(lines)


def grid(cards):
    return '<div class="projects">\n' + "\n\n".join(
        "\n".join("    " + line for line in item.splitlines()) for item in cards
    ) + '\n</div>'


def archive(projects):
    used = {category for p in projects for category in p["categories"]}
    options = "\n".join(f'            <option value="{key}">{escape(label)}</option>'
                        for key, label in CATEGORIES.items() if key in used)
    return f'''<form class="archive__filters" id="project-filters" hidden role="search" aria-label="Filter projects">
    <label for="project-search">Search projects
        <input id="project-search" type="search" placeholder="Name, topic, or technology">
    </label>
    <label for="project-category">Category
        <select id="project-category">
            <option value="">All categories</option>
{options}
        </select>
    </label>
    <button type="reset" class="btn btn--secondary">Reset filters</button>
</form>
<p class="archive__count" id="project-count" role="status">{len(projects)} projects</p>
<p class="archive__empty" id="project-empty" hidden>No matches. Try another search or reset the filters.</p>
{grid(card(p) for p in projects)}'''


def replace(path, marker, markup):
    original = path.read_bytes()
    begin = f"<!-- BEGIN GENERATED: {marker} -->".encode()
    end = f"<!-- END GENERATED: {marker} -->".encode()
    if original.count(begin) != 1 or original.count(end) != 1:
        raise ValueError(f"Expected one marker pair in {path.name}")
    match = re.search(rb"(?m)^([ ]*)" + re.escape(begin) + rb"\n.*?^\1" + re.escape(end) + rb"$", original, re.S)
    if not match:
        raise ValueError(f"Unordered or misaligned markers in {path.name}")
    indent = match[1]
    body = b"\n".join(indent + line.encode("utf-8") if line else b"" for line in markup.splitlines())
    return original, original[:match.start()] + indent + begin + b"\n" + body + b"\n" + indent + end + original[match.end():]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Check generated sections without writing.")
    args = parser.parse_args()
    projects = load_projects()
    featured = [p for p in projects if p.get("featured") is True]
    if len(featured) != 4:
        raise ValueError("Expected four featured projects")
    homepage = grid(card(p, i) for i, p in enumerate(featured, 1))
    homepage += f'\n<a class="btn btn--secondary archive__link" href="projects.html">View all projects ({len(projects)})</a>'
    targets = [(local_file("index.html"), "featured-projects", homepage),
               (local_file("projects.html"), "project-archive", archive(projects))]
    changes = [(path, *replace(path, marker, body)) for path, marker, body in targets]
    stale = [path.name for path, original, result in changes if original != result]
    if args.check and stale:
        raise SystemExit("Stale generated sections: " + ", ".join(stale))
    for path, original, result in changes:
        if original != result:
            path.write_bytes(result)
    print(f"{len(featured)} featured, {len(projects)} archive projects; " +
          ("updated " + ", ".join(stale) if stale else "generated sections up to date"))


if __name__ == "__main__":
    main()
