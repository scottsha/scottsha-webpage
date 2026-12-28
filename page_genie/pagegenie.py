#!/usr/bin/env python3
"""Static HTML generator for scottsha.com (pure Python standard library)."""

from __future__ import annotations

import argparse
import csv
import html
import json
import urllib.error
import urllib.request
from datetime import date
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
PUBLIC_DIR = BASE_DIR.parent / "public_html"
SITE_URL = "https://scottsha.com"

NAV_ITEMS = [
    ("CV", "sscott_cv.pdf"),
    ("GCMC", "https://gothamcitymusic.org/"),
    ("Papers", "researchings.html"),
    ("Posters", "posters.html"),
    ("Teaching", "teachings.html"),
    ("Math!", "mathings.html"),
]

STUDENT_RESOURCES = [
    ("Math Lab", "https://www.math.gatech.edu/academics/undergraduate/tutors-and-labs", "Drop-in tutoring and help from Georgia Tech Math Lab."),
    ("Math Stack Exchange", "https://math.stackexchange.com/", "Math Q&A forum."),
    ("Paul's Online Math Notes", "https://tutorial.math.lamar.edu/", "Tutorials and practice for Algebra, Calc I-III, and Differential Equations."),
    ("Khan Academy Math", "https://www.khanacademy.org/math", "Interactive math lessons and exercises."),
    ("Patrick's Just Math Tutorials", "https://www.youtube.com/@patrickjmt", "Concise math video tutorials."),
    ("Numberphile", "https://www.youtube.com/user/numberphile", "Great math videos."),
]

PAST_CLASSES = [
    ("Spring 2018", "Math 3012: Applied Combinatorics", "teach/3012spring18/math3012.html"),
    ("Fall 2017", "Math 1551: Differential Calculus", "teach/1551fall17/math1551.html"),
    ("Spring 2017", "Math 2552: Differential Equations", "teach/2552spring17/math2552.html"),
    ("Summer 2016", "Math 1711: Finite Math", "teach/1711sum16/math1711.html"),
    ("Fall 2015", "Math 1551: Differential Calculus", "teach/1551fall15/math1551.html"),
    ("Summer 2015", "Math 3012: Applied Combinatorics", "teach/3012sum15/math3012.html"),
    ("Spring 2015", "Math 2403 N3: Differential Equations", None),
    ("", "Math 2605 C5: Calc III for Computer Science", None),
    ("Fall 2014", "Math 2602: Linear and Discrete Mathematics", None),
    ("Summer 2014", "Math 2602: Linear and Discrete Mathematics", None),
    ("Spring 2014", "Math 2602 K3: Linear and Discrete Mathematics", None),
    ("Fall 2013", "Math 1502: Calc II", None),
    ("Summer 2013", "Math 2403 A1: Differential Equations", None),
    ("Spring 2013", "Math 2401 F1: Calc III", None),
    ("", "Math 2411 HP: Calc III Honors", None),
    ("Fall 2012", "Math 2401: Calc III", None),
]


def esc(value: str) -> str:
    return html.escape((value or "").strip(), quote=True)


def check_url(url: str, timeout: float = 5.0) -> bool:
    req = urllib.request.Request(
        url,
        method="HEAD",
        headers={"User-Agent": "scottsha-pagegenie/2.0"},
    )
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            return 200 <= resp.status < 400
    except urllib.error.HTTPError as err:
        if err.code == 405:
            try:
                get_req = urllib.request.Request(
                    url,
                    method="GET",
                    headers={"User-Agent": "scottsha-pagegenie/2.0"},
                )
                with urllib.request.urlopen(get_req, timeout=timeout) as resp:
                    return 200 <= resp.status < 400
            except Exception:
                return False
        return False
    except Exception:
        return False


def render_nav(active_href: str = "", prefix: str = "") -> str:
    items_html = []
    for label, href in NAV_ITEMS:
        is_external = href.startswith("http://") or href.startswith("https://")
        full_href = href if is_external else f"{prefix}{href}"
        current_attr = ' aria-current="page"' if href == active_href else ""
        items_html.append(
            f'          <li><a href="{esc(full_href)}"{current_attr}>{esc(label)}</a></li>'
        )
    nav_list = "\n".join(items_html)
    home_href = f"{prefix}index.html"
    return f"""  <header class="site-header">
    <nav class="site-nav" aria-label="Primary">
      <a class="site-brand" href="{esc(home_href)}">Shane Scott</a>
      <button class="site-nav-toggle" type="button" aria-expanded="false" aria-controls="site-nav-menu">
        Menu
      </button>
      <ul class="site-nav-links" id="site-nav-menu">
{nav_list}
      </ul>
    </nav>
  </header>"""


def render_page(
    *,
    title: str,
    description: str,
    body_html: str,
    active_href: str = "",
    canonical_path: str = "/",
    extra_head: str = "",
    extra_scripts: str = "",
    prefix: str = "",
) -> str:
    canonical_url = f"{SITE_URL}{canonical_path}"
    nav_html = render_nav(active_href=active_href, prefix=prefix)
    head_block = f"\n{extra_head}" if extra_head else ""
    scripts_block = f"\n{extra_scripts}" if extra_scripts else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="utf-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{esc(title)}</title>
  <meta name="description" content="{esc(description)}" />
  <link rel="canonical" href="{esc(canonical_url)}" />
  <meta property="og:title" content="{esc(title)}" />
  <meta property="og:description" content="{esc(description)}" />
  <meta property="og:type" content="website" />
  <meta property="og:url" content="{esc(canonical_url)}" />
  <link rel="icon" href="{esc(prefix)}tenta.ico" />
  <link rel="stylesheet" href="{esc(prefix)}css/site.css" />{head_block}
</head>
<body class="site-body">
{nav_html}
  <main class="site-main">
{body_html}
  </main>
  <script src="{esc(prefix)}js/nav.js" defer></script>{scripts_block}
</body>
</html>
"""


def load_csv(path: Path) -> list[dict[str, str]]:
    with path.open(newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        return [{k: (v or "").strip() for k, v in row.items()} for row in reader]


def render_tile_media(icon: str, alt_text: str, eager: bool) -> str:
    if icon.endswith(".mp4"):
        stem = icon[:-4]
        webm_path = f"{stem}.webm"
        poster_path = f"{stem}_poster.webp"
        poster_attr = (
            f' poster="{esc(poster_path)}"'
            if (PUBLIC_DIR / poster_path).exists()
            else ""
        )
        webm_source = (
            f'\n            <source src="{esc(webm_path)}" type="video/webm" />'
            if (PUBLIC_DIR / webm_path).exists()
            else ""
        )
        return (
            f'          <video autoplay loop muted playsinline preload="metadata"{poster_attr} '
            f'aria-label="{esc(alt_text)}">{webm_source}\n'
            f'            <source src="{esc(icon)}" type="video/mp4" />\n'
            f"          </video>"
        )
    loading_attr = "" if eager else ' loading="lazy"'
    return (
        f'          <img src="{esc(icon)}" alt="{esc(alt_text)}" '
        f'width="600" height="600" decoding="async"{loading_attr} />'
    )


def abs_url(href: str) -> str:
    if href.startswith("http://") or href.startswith("https://"):
        return href
    return f"{SITE_URL}/{href.lstrip('/')}"


def build_json_ld(tome: list[dict[str, str]]) -> str:
    visible = [row for row in tome if row.get("type") not in ("poster_n", "paper_n")]
    papers = [row for row in tome if row.get("type") in ("paper", "paper_n")]

    graph = [
        {
            "@type": "Person",
            "@id": f"{SITE_URL}/#person",
            "name": "Shane Scott",
            "url": f"{SITE_URL}/",
            "description": "Mathematician and computational geometry software engineer (Ph.D. in Mathematics, Georgia Tech).",
            "sameAs": [
                "https://github.com/scottsha",
                "https://www.linkedin.com/in/scottsha",
                "https://gothamcitymusic.org/",
            ],
            "alumniOf": [
                {
                    "@type": "CollegeOrUniversity",
                    "name": "Georgia Institute of Technology",
                    "url": "https://www.gatech.edu/",
                },
                {
                    "@type": "CollegeOrUniversity",
                    "name": "Kansas State University",
                    "url": "https://www.k-state.edu/",
                },
            ],
            "knowsAbout": [
                "Computational Geometry",
                "Algorithm Design",
                "Engineering Design Automation",
                "Surface Topology",
                "Mathematics",
                "C++",
                "Python",
            ],
        },
        {
            "@type": "WebSite",
            "@id": f"{SITE_URL}/#website",
            "name": "Shane Scott",
            "url": f"{SITE_URL}/",
            "description": "Projects, engineering work, mathematics research, lectures, and interactive tools by Shane Scott.",
            "author": {"@id": f"{SITE_URL}/#person"},
        },
        {
            "@type": "ItemList",
            "@id": f"{SITE_URL}/#projects",
            "name": "Selected Projects, Roles, Research, and Lectures",
            "itemListElement": [
                {
                    "@type": "ListItem",
                    "position": idx + 1,
                    "name": row["title"],
                    "url": abs_url(row["link"]),
                }
                for idx, row in enumerate(visible)
            ],
        },
    ]

    for row in papers:
        article = {
            "@type": "ScholarlyArticle",
            "name": row["title"],
            "url": abs_url(row["link"]),
            "author": {"@id": f"{SITE_URL}/#person"},
        }
        if row.get("reference"):
            article["description"] = row["reference"]
        graph.append(article)

    payload = {"@context": "https://schema.org", "@graph": graph}
    serialized = json.dumps(payload, indent=2, ensure_ascii=False).replace("</", "<\\/")
    return f'  <script type="application/ld+json">\n{serialized}\n  </script>'


def build_index(tome: list[dict[str, str]]) -> str:
    cards = []
    visible = [row for row in tome if row.get("type") not in ("poster_n", "paper_n")]
    for idx, row in enumerate(visible):
        title = row["title"]
        link = row["link"]
        icon = row["icon"]
        alt_text = row.get("description") or title
        media_html = render_tile_media(icon, alt_text, eager=(idx < 6))
        cards.append(
            f"""      <a class="tile-card" href="{esc(link)}">
        <div class="tile-media">
{media_html}
        </div>
        <span class="tile-label">{esc(title)}</span>
      </a>"""
        )
    body = (
        '    <h1 class="sr-only">Shane Scott</h1>\n'
        '    <div class="tile-grid">\n'
        + "\n".join(cards)
        + "\n    </div>"
    )
    return render_page(
        title="Shane Scott",
        description="Projects, engineering work, mathematics research, lectures, and interactive tools by Shane Scott.",
        body_html=body,
        active_href="index.html",
        canonical_path="/",
        extra_head=build_json_ld(tome),
    )


def build_papers(tome: list[dict[str, str]]) -> str:
    papers = [row for row in tome if row.get("type") in ("paper", "paper_n")]
    items = []
    for row in papers:
        title = row["title"]
        link = row["link"]
        icon = row["icon"]
        ref = row["reference"]
        gitlink = row.get("gitlink", "")
        meta_html = (
            f'\n          <div class="paper-meta"><a href="{esc(gitlink)}">Code on GitHub</a></div>'
            if gitlink
            else ""
        )
        items.append(
            f"""      <article class="paper-item">
        <a class="paper-thumb" href="{esc(link)}">
          <img src="{esc(icon)}" alt="{esc(title)}" width="112" height="112" loading="lazy" decoding="async" />
        </a>
        <div class="paper-ref">
          <a href="{esc(link)}">{esc(ref)}</a>{meta_html}
        </div>
      </article>"""
        )
    body = (
        '    <h1 class="page-title">Papers</h1>\n'
        '    <div class="paper-list">\n'
        + "\n".join(items)
        + "\n    </div>"
    )
    return render_page(
        title="Papers — Shane Scott",
        description="Mathematics, computational geometry, and physics publications by Shane Scott.",
        body_html=body,
        active_href="researchings.html",
        canonical_path="/researchings.html",
    )


def build_posters(tome: list[dict[str, str]]) -> str:
    posters = [row for row in tome if row.get("type") in ("poster", "poster_n")]
    items = []
    for idx, row in enumerate(posters):
        link = row["link"]
        title = row.get("title") or Path(link).stem.replace("_", " ").title()
        thumb_rel = f"pres_n_post/thumbs/{Path(link).stem}.webp"
        img_src = thumb_rel if (PUBLIC_DIR / thumb_rel).exists() else link
        loading_attr = "" if idx == 0 else ' loading="lazy"'
        items.append(
            f"""      <figure class="poster-card">
        <a href="{esc(link)}">
          <img src="{esc(img_src)}" alt="{esc(title)} poster" decoding="async"{loading_attr} />
        </a>
        <figcaption class="poster-caption">
          <span>{esc(title)}</span>
          <a href="{esc(link)}">Open full vector SVG</a>
        </figcaption>
      </figure>"""
        )
    body = (
        '    <h1 class="page-title">Posters</h1>\n'
        '    <div class="poster-list">\n'
        + "\n".join(items)
        + "\n    </div>"
    )
    return render_page(
        title="Posters — Shane Scott",
        description="Research and conference posters by Shane Scott.",
        body_html=body,
        active_href="posters.html",
        canonical_path="/posters.html",
    )


def build_teachings() -> str:
    resource_rows = []
    for label, href, desc in STUDENT_RESOURCES:
        resource_rows.append(
            f"""      <div class="resource-row">
        <a class="btn btn-block" href="{esc(href)}">{esc(label)}</a>
        <div class="resource-desc">{esc(desc)}</div>
      </div>"""
        )

    course_rows = []
    for term, name, href in PAST_CLASSES:
        term_text = f"{term}:" if term else ""
        if href:
            name_html = f'<a href="{esc(href)}">{esc(name)}</a>'
        else:
            name_html = esc(name)
        course_rows.append(
            f"""      <div class="course-row">
        <div class="course-term">{esc(term_text)}</div>
        <div class="course-name">{name_html}</div>
      </div>"""
        )

    body = (
        '    <h1 class="page-title">Teaching</h1>\n'
        '    <h2 class="section-heading">Suggested Links for Students</h2>\n'
        '    <div class="resource-list">\n'
        + "\n".join(resource_rows)
        + "\n    </div>\n"
        '    <h2 class="section-heading">Past Classes</h2>\n'
        '    <div class="course-list">\n'
        + "\n".join(course_rows)
        + "\n    </div>"
    )
    return render_page(
        title="Teaching — Shane Scott",
        description="Mathematics courses taught at Georgia Tech and student learning resources.",
        body_html=body,
        active_href="teachings.html",
        canonical_path="/teachings.html",
    )


def build_mathings(links: list[dict[str, str]]) -> str:
    active_links = [
        row for row in links if row.get("active", "true").lower() == "true"
    ]
    urls = [row["link"] for row in active_links]
    urls_json = json.dumps(urls)
    random_script = f"""  <script>
    (function () {{
      var urls = {urls_json};
      var btn = document.getElementById("random-math-link");
      if (!btn || !urls.length) return;
      btn.addEventListener("click", function () {{
        var idx = Math.floor(Math.random() * urls.length);
        window.open(urls[idx], "_blank", "noopener,noreferrer");
      }});
    }})();
  </script>"""

    cards = []
    for row in active_links:
        cards.append(
            f'      <a class="btn btn-block" href="{esc(row["link"])}">{esc(row["title"])}</a>'
        )
    body = (
        '    <div class="random-bar">\n'
        '      <button type="button" class="btn" id="random-math-link">RANDOM</button>\n'
        "    </div>\n"
        '    <div class="link-grid">\n'
        + "\n".join(cards)
        + "\n    </div>"
    )
    return render_page(
        title="Math! — Shane Scott",
        description="A curated collection of mathematics websites, visualizations, and references.",
        body_html=body,
        active_href="mathings.html",
        canonical_path="/mathings.html",
        extra_scripts=random_script,
    )


def build_about() -> str:
    body = """    <div class="info-card">
      <div class="about-layout">
        <img class="about-avatar" src="face.jpg" alt="Shane Scott" width="120" height="120" />
        <div>
          <h1 class="page-title" style="margin-bottom: 0.4rem;">Shane Scott</h1>
          <p style="margin: 0 0 0.75rem;">
            Mathematics Ph.D. from <a href="https://www.math.gatech.edu/">Georgia Institute of Technology</a>.
          </p>
          <p style="margin: 0;">
            <a href="sscott_cv.pdf">Curriculum Vitae (PDF)</a> &middot;
            <a href="https://github.com/scottsha">GitHub</a> &middot;
            <a href="https://www.linkedin.com/in/scottsha">LinkedIn</a>
          </p>
        </div>
      </div>
    </div>"""
    return render_page(
        title="About — Shane Scott",
        description="About Shane Scott and links to CV, GitHub, and LinkedIn.",
        body_html=body,
        canonical_path="/about.html",
    )


def build_404() -> str:
    body = """    <div class="info-card" style="text-align: center;">
      <h1 class="page-title">Page Not Found (404)</h1>
      <p style="color: var(--text-muted); margin-bottom: 1.5rem;">
        The page or file you requested could not be found.
      </p>
      <a class="btn" href="/index.html">Back to Home</a>
    </div>"""
    return render_page(
        title="Page Not Found — Shane Scott",
        description="404 Page Not Found on scottsha.com.",
        body_html=body,
        canonical_path="/404.shtml",
        prefix="/",
    )


def build_sitemap() -> str:
    today = date.today().isoformat()
    paths = [
        "/",
        "/researchings.html",
        "/posters.html",
        "/teachings.html",
        "/mathings.html",
        "/yellow_gui.html",
        "/sscott_cv.pdf",
        "/teach/3012spring18/math3012.html",
        "/teach/1551fall17/math1551.html",
        "/teach/2552spring17/math2552.html",
        "/teach/1711sum16/math1711.html",
        "/teach/1551fall15/math1551.html",
        "/teach/3012sum15/math3012.html",
    ]
    entries = "\n".join(
        f"  <url><loc>{SITE_URL}{p}</loc><lastmod>{today}</lastmod></url>"
        for p in paths
    )
    return (
        '<?xml version="1.0" encoding="UTF-8"?>\n'
        '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
        f"{entries}\n"
        "</urlset>\n"
    )


def build_llms_txt(tome: list[dict[str, str]]) -> str:
    visible = [row for row in tome if row.get("type") not in ("poster_n", "paper_n")]
    papers = [row for row in tome if row.get("type") in ("paper", "paper_n")]
    posters = [row for row in tome if row.get("type") in ("poster", "poster_n")]

    lines = [
        "# Shane Scott",
        "",
        "> Personal website of Shane Scott — mathematician (Ph.D., Georgia Tech) and computational geometry software engineer.",
        "",
        "## Key Pages",
        f"- [Home]({SITE_URL}/): Minimalist index of engineering roles, projects, research, and lectures.",
        f"- [Curriculum Vitae (PDF)]({SITE_URL}/sscott_cv.pdf): Full CV.",
        f"- [Papers]({SITE_URL}/researchings.html): Published papers and Ph.D. dissertation.",
        f"- [Posters]({SITE_URL}/posters.html): Research and conference posters.",
        f"- [Teaching]({SITE_URL}/teachings.html): Georgia Tech course archives and student math resources.",
        f"- [Math!]({SITE_URL}/mathings.html): Curated collection of mathematics sites and visualizations.",
        f"- [Yellow Pince-nez]({SITE_URL}/yellow_gui.html): Interactive puzzle game and solver.",
        "",
        "## External Profiles",
        "- [GitHub](https://github.com/scottsha)",
        "- [LinkedIn](https://www.linkedin.com/in/scottsha)",
        "- [Gotham City Music Collective](https://gothamcitymusic.org/)",
        "",
        "## Featured Work & Projects",
    ]
    for row in visible:
        desc = f": {row['description']}" if row.get("description") else ""
        lines.append(f"- [{row['title']}]({abs_url(row['link'])}){desc}")

    lines.extend(["", "## Publications"])
    for row in papers:
        ref = f": {row['reference']}" if row.get("reference") else ""
        lines.append(f"- [{row['title']}]({abs_url(row['link'])}){ref}")

    lines.extend(["", "## Posters"])
    for row in posters:
        title = row.get("title") or Path(row["link"]).stem.replace("_", " ").title()
        lines.append(f"- [{title}]({abs_url(row['link'])})")

    lines.extend(["", "## Course Archives"])
    for term, name, href in PAST_CLASSES:
        if href:
            lines.append(f"- [{term} — {name}]({abs_url(href)})")

    return "\n".join(lines) + "\n"


def main() -> None:
    parser = argparse.ArgumentParser(description="Generate static pages for scottsha.com")
    parser.add_argument(
        "--check-links",
        action="store_true",
        help="Check external links in tome_of_links.csv and report status.",
    )
    args = parser.parse_args()

    tome = load_csv(BASE_DIR / "tome.csv")
    links = load_csv(BASE_DIR / "tome_of_links.csv")

    if args.check_links:
        for row in links:
            ok = check_url(row["link"])
            row["active"] = "true" if ok else "false"
            print(f"[{'UP  ' if ok else 'DOWN'}] {row['title']} -> {row['link']}")

    outputs = {
        PUBLIC_DIR / "index.html": build_index(tome),
        PUBLIC_DIR / "researchings.html": build_papers(tome),
        PUBLIC_DIR / "posters.html": build_posters(tome),
        PUBLIC_DIR / "teachings.html": build_teachings(),
        PUBLIC_DIR / "mathings.html": build_mathings(links),
        PUBLIC_DIR / "about.html": build_about(),
        PUBLIC_DIR / "404.shtml": build_404(),
        PUBLIC_DIR / "sitemap.xml": build_sitemap(),
        PUBLIC_DIR / "llms.txt": build_llms_txt(tome),
    }

    for path, content in outputs.items():
        path.write_text(content, encoding="utf-8")
        print(f"Wrote {path.relative_to(BASE_DIR.parent)}")


if __name__ == "__main__":
    main()
