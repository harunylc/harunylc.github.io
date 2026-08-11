#!/usr/bin/env python3
"""
CV build - tek kaynaktan (src/cv.json) tum ciktilari uretir.

    python src/build.py            # HTML + PDF + site + surum
    python src/build.py --no-pdf   # sadece HTML (hizli onizleme)
    python src/build.py --no-site  # index.html'e dokunma

Gereksinim:  pip install jinja2 weasyprint
"""

import json
import re
import sys
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
CV_DIR = ROOT / "cv"
LANGS = ("en", "tr")


def pick(lang):
    """{en:.., tr:..} sozlugunu ya da duz string'i dogru dile cevirir."""

    def t(value):
        if isinstance(value, dict):
            return value.get(lang, value.get("en", ""))
        return value if value is not None else ""

    return t


def build_html(cv, lang, env):
    tpl = env.get_template("cv-template.html")
    return tpl.render(
        cv=cv,
        m=cv["meta"],
        L=cv["labels"],
        S=cv["status_labels"],
        lang=lang,
        t=pick(lang),
    )


def check_overflow(html):
    """A4'e sigmayan icerik sessizce kirpilir (.body overflow:hidden).
    Kirpilma layout asamasinda olur: A4 sayfada olcum yapilirsa tasan metin
    kutulari hic uretilmez ve tasma gorunmez (12 projede bile en derin metin
    283mm'de doyuyordu). Bu yuzden olcum ayri bir geciste, cok uzun sayfa +
    overflow:visible ile yapilir; icerik tam serilir ve en alttaki metnin
    konumu A4 siniriyla karsilastirilir. Uretilen PDF'e bu stiller yazilmaz.
    NOT: WeasyPrint ic birimi CSS pixel (96dpi), punto degil."""
    from weasyprint import HTML

    limit_mm = 292.0  # A4 297mm - alt pay
    measure_css = "<style>@page{size:210mm 1000mm}.body{overflow:visible}</style>"
    measured = html.replace("</head>", measure_css + "</head>")
    page = HTML(string=measured).render().pages[0]._page_box
    deepest = [0.0]

    def walk(box):
        text = getattr(box, "text", None)
        if isinstance(text, str) and text.strip():
            h = box.height if isinstance(box.height, (int, float)) else 0
            deepest[0] = max(deepest[0], box.position_y + h)
        for child in getattr(box, "all_children", lambda: [])():
            walk(child)

    walk(page)
    bottom_mm = deepest[0] / 96 * 25.4
    if bottom_mm > limit_mm:
        print(f"  !! UYARI: icerik {bottom_mm:.0f}mm, sinir {limit_mm:.0f}mm - KIRPILDI.")
        print("     cv.json'dan metin kisalt veya bir projeyi other_work'e tasi.")
        return False
    print(f"     ({bottom_mm:.0f}mm / {limit_mm:.0f}mm, {limit_mm - bottom_mm:.0f}mm bos)")
    return True


def update_site(cv):
    """index.html icindeki BUILD isaretcileri arasini cv.json'dan doldurur."""
    index = ROOT / "index.html"
    if not index.exists():
        print("  ! index.html yok, site adimi atlandi")
        return

    html = index.read_text(encoding="utf-8")
    original = html
    en, tr = pick("en"), pick("tr")

    cards = []
    for p in cv["projects"]:
        status = cv["status_labels"].get(p.get("status"), {})
        tags = "\n     ".join(
            f'<span class="ptag ptag-{"engine" if i == 0 else "platform" if i == 1 else "type"}">'
            f'<span data-lang="en">{en(c["label"])}</span>'
            f'<span data-lang="tr">{tr(c["label"])}</span></span>'
            for i, c in enumerate(p["tags"])
        )
        href = f'https://{p["link"]}' if p.get("link") else "#projects"
        cards.append(
            f'''  <a class="project-card reveal" href="{href}" target="_blank">
   <div class="project-card-left">
    <div class="project-card-header"><span class="project-card-title">{p["title"]}</span></div>
    <div class="project-card-tags">
     {tags}
     <span class="ptag ptag-status"><span data-lang="en">{en(status)}</span><span data-lang="tr">{tr(status)}</span></span>
    </div>
    <p class="project-card-desc">
     <span data-lang="en">{en(p["desc"])}</span>
     <span data-lang="tr">{tr(p["desc"])}</span>
    </p>
    <p class="project-card-meta">
     <span data-lang="en">Role: {en(p["role"])}</span>
     <span data-lang="tr">Rol: {tr(p["role"])}</span>
    </p>
   </div>
   <div class="project-card-right"><div class="project-arrow">↗</div></div>
  </a>'''
        )

    html = replace_block(html, "projects", "\n\n".join(cards))

    rows = []
    for x in cv["experience"]:
        rows.append(
            f'''  <div class="exp-row reveal">
   <div class="exp-row-head">
    <span class="exp-row-role"><span data-lang="en">{en(x["role"])}</span><span data-lang="tr">{tr(x["role"])}</span></span>
    <span class="exp-row-org">{en(x.get("org", ""))}</span>
    <span class="exp-row-date"><span data-lang="en">{en(x["date"])}</span><span data-lang="tr">{tr(x["date"])}</span></span>
   </div>
   <p><span data-lang="en">{en(x["desc"])}</span><span data-lang="tr">{tr(x["desc"])}</span></p>
  </div>'''
        )
    html = replace_block(html, "experience", "\n\n".join(rows))

    # PDF linklerindeki ?v=N surumunu esitle
    html = re.sub(r"(cv/cv-(?:en|tr)\.pdf\?v=)\d+", lambda m: m.group(1) + str(cv["version"]), html)

    if html != original:
        index.write_text(html, encoding="utf-8")
        print("  index.html guncellendi")
    else:
        print("  index.html degismedi")


def replace_block(html, name, content):
    """<!-- BUILD:name --> ... <!-- /BUILD:name --> arasini degistirir."""
    pattern = re.compile(
        rf"(<!-- BUILD:{name} -->).*?(<!-- /BUILD:{name} -->)", re.S
    )
    if not pattern.search(html):
        print(f"  ! index.html icinde BUILD:{name} isaretcisi yok, atlandi")
        return html
    return pattern.sub(lambda m: f"{m.group(1)}\n{content}\n {m.group(2)}", html)


def main():
    no_pdf = "--no-pdf" in sys.argv
    no_site = "--no-site" in sys.argv

    overflowed = []
    cv = json.loads((SRC / "cv.json").read_text(encoding="utf-8"))
    env = Environment(loader=FileSystemLoader(SRC), autoescape=True)
    CV_DIR.mkdir(exist_ok=True)

    for lang in LANGS:
        html = build_html(cv, lang, env)
        out = CV_DIR / f"cv-{lang}.html"
        out.write_text(html, encoding="utf-8")
        print(f"  {out.relative_to(ROOT)}")

        if not no_pdf:
            from weasyprint import HTML

            ok = check_overflow(html)
            pdf = CV_DIR / f"cv-{lang}.pdf"
            HTML(string=html, base_url=str(CV_DIR)).write_pdf(pdf)
            print(f"  {pdf.relative_to(ROOT)}{'' if ok else '  <-- KIRPILDI'}")
            if not ok:
                overflowed.append(lang)

    if not no_site:
        update_site(cv)

    print(f"\nBitti. Surum: v{cv['version']}")
    if overflowed:
        print(f"HATA: {', '.join(overflowed)} tek sayfaya sigmadi - icerik kirpildi.")
        sys.exit(1)


if __name__ == "__main__":
    main()
