#!/usr/bin/env python3
"""
CV build - tek kaynaktan (src/cv.json) tum ciktilari uretir.

    python src/build.py            # HTML + PDF + site + surum
    python src/build.py --no-pdf   # sadece HTML (hizli onizleme)
    python src/build.py --no-site  # index.html'e dokunma

Gereksinim:  pip install jinja2   (+ Chrome veya Edge, PDF icin)
PDF, Chrome/Edge headless "print to PDF" ile uretilir (GTK/WeasyPrint gerekmez).
"""

import json
import os
import re
import shutil
import subprocess
import sys
from html import escape
from pathlib import Path

from jinja2 import Environment, FileSystemLoader

ROOT = Path(__file__).resolve().parent.parent
SRC = ROOT / "src"
CV_DIR = ROOT / "cv"
LANGS = ("en", "tr")


def pick(lang):
    """{en:.., tr:..} sozlugunu ya da duz degeri dogru dile cevirir."""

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


# ---------------------------------------------------------------- PDF

def find_browser():
    """Chrome ya da Edge'i bulur (CV_BROWSER ortam degiskeni onceliklidir)."""
    candidates = [os.environ.get("CV_BROWSER", "")]
    for base in (os.environ.get("PROGRAMFILES", ""), os.environ.get("PROGRAMFILES(X86)", ""),
                 os.environ.get("LOCALAPPDATA", "")):
        if base:
            candidates += [
                os.path.join(base, "Google", "Chrome", "Application", "chrome.exe"),
                os.path.join(base, "Microsoft", "Edge", "Application", "msedge.exe"),
            ]
    candidates += [shutil.which(n) or "" for n in
                   ("chrome", "google-chrome", "chromium", "chromium-browser", "msedge")]
    for c in candidates:
        if c and Path(c).exists():
            return c
    return None


def write_pdf(browser, html_path, pdf_path):
    pdf_path.unlink(missing_ok=True)
    cmd = [
        browser,
        "--headless=new",
        "--disable-gpu",
        "--no-pdf-header-footer",
        "--no-first-run",
        "--disable-extensions",
        f"--user-data-dir={ROOT / '.build-profile'}",
        f"--print-to-pdf={pdf_path}",
        html_path.resolve().as_uri(),
    ]
    subprocess.run(cmd, check=True, capture_output=True, timeout=120)
    if not pdf_path.exists():
        raise RuntimeError(f"PDF uretilemedi: {pdf_path}")


def page_count(pdf_path):
    try:
        from pypdf import PdfReader

        return len(PdfReader(str(pdf_path)).pages)
    except ImportError:
        data = pdf_path.read_bytes()
        return len(re.findall(rb"/Type\s*/Page[^s]", data))


# ---------------------------------------------------------------- SITE

def bilingual(en_text, tr_text):
    # Iki dilde ayni metin (Unity, PC / Steam...) marka/ozel addir: TR modunda
    # text-transform:uppercase "UNİTY" yapmasin diye lang="en" isaretlenir.
    tr_lang = ' lang="en"' if en_text == tr_text else ""
    return (f'<span data-lang="en">{escape(en_text)}</span>'
            f'<span data-lang="tr"{tr_lang}>{escape(tr_text)}</span>')


def bullets_html(item, en, tr):
    en_list, tr_list = en(item["bullets"]), tr(item["bullets"])
    lis = "".join(f"<li>{bilingual(a, b)}</li>" for a, b in zip(en_list, tr_list))
    return f"<ul>{lis}</ul>"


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
            f'{bilingual(en(c["label"]), tr(c["label"]))}</span>'
            for i, c in enumerate(p["tags"])
        )
        href = f'https://{p["link"]}' if p.get("link") else None
        tag_open = (f'<a class="project-card reveal" href="{href}" target="_blank" rel="noopener">'
                    if href else '<div class="project-card reveal">')
        tag_close = "</a>" if href else "</div>"
        arrow = '<div class="project-arrow">↗</div>' if href else ""
        cards.append(
            f'''  {tag_open}
   <div class="project-card-left">
    <div class="project-card-header"><h3 class="project-card-title">{escape(p["title"])}</h3></div>
    <div class="project-card-tags">
     {tags}
     <span class="ptag ptag-status">{bilingual(en(status), tr(status))}</span>
    </div>
    <div class="project-card-desc">{bullets_html(p, en, tr)}</div>
    <p class="project-card-meta">
     <span data-lang="en">Role: {escape(en(p["role"]))} · Tech: {escape(en(p["stack"]))}</span>
     <span data-lang="tr">Rol: {escape(tr(p["role"]))} · Teknolojiler: {escape(tr(p["stack"]))}</span>
    </p>
   </div>
   <div class="project-card-right">{arrow}</div>
  {tag_close}'''
        )

    html = replace_block(html, "projects", "\n\n".join(cards))

    rows = []
    for x in cv["experience"] + cv.get("leadership", []):
        rows.append(
            f'''  <div class="exp-row reveal">
   <div class="exp-row-head">
    <h3 class="exp-row-role">{bilingual(en(x["role"]), tr(x["role"]))}</h3>
    <span class="exp-row-org">{bilingual(en(x["org"]), tr(x["org"]))}</span>
    <span class="exp-row-date">{bilingual(en(x["date"]), tr(x["date"]))}</span>
   </div>
   {bullets_html(x, en, tr)}
  </div>'''
        )
    html = replace_block(html, "experience", "\n\n".join(rows))

    skill_cards = []
    groups = cv["skills"] + [{
        "icon": "🌐",
        "title": cv["labels"]["languages"],
        "items": {
            "en": [f'{en(l["name"])} ({en(l["level"])})' for l in cv["languages"]],
            "tr": [f'{tr(l["name"])} ({tr(l["level"])})' for l in cv["languages"]],
        },
    }]
    for g in groups:
        tags = "\n    ".join(
            f'<span class="skill-tag">{bilingual(a, b) if a != b else escape(a)}</span>'
            for a, b in zip(en(g["items"]), tr(g["items"]))
        )
        skill_cards.append(
            f'''  <div class="skill-card reveal">
   <div class="skill-card-icon" aria-hidden="true">{g.get("icon", "")}</div>
   <h3>{bilingual(en(g["title"]), tr(g["title"]))}</h3>
   <div class="skill-tags">
    {tags}
   </div>
  </div>'''
        )
    html = replace_block(html, "skills", "\n".join(skill_cards))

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


# ---------------------------------------------------------------- MAIN

def main():
    no_pdf = "--no-pdf" in sys.argv
    no_site = "--no-site" in sys.argv

    cv = json.loads((SRC / "cv.json").read_text(encoding="utf-8"))
    max_pages = int(cv.get("max_pages", 1))
    env = Environment(loader=FileSystemLoader(SRC), autoescape=True)
    CV_DIR.mkdir(exist_ok=True)

    browser = None
    if not no_pdf:
        browser = find_browser()
        if not browser:
            print("HATA: Chrome/Edge bulunamadi. CV_BROWSER=<chrome.exe yolu> ayarla ya da --no-pdf kullan.")
            sys.exit(1)

    too_long = []
    for lang in LANGS:
        html = build_html(cv, lang, env)
        out = CV_DIR / f"cv-{lang}.html"
        out.write_text(html, encoding="utf-8")
        print(f"  {out.relative_to(ROOT)}")

        if browser:
            pdf = CV_DIR / f"cv-{lang}.pdf"
            write_pdf(browser, out, pdf)
            n = page_count(pdf)
            flag = "" if n <= max_pages else f"  <-- {max_pages} sayfa siniri asildi"
            print(f"  {pdf.relative_to(ROOT)}  ({n} sayfa){flag}")
            if n > max_pages:
                too_long.append(f"{lang}={n}")

    shutil.rmtree(ROOT / ".build-profile", ignore_errors=True)

    if not no_site:
        update_site(cv)

    print(f"\nBitti. Surum: v{cv['version']}")
    if too_long:
        print(f"HATA: sayfa siniri ({max_pages}) asildi: {', '.join(too_long)}. "
              "cv.json'dan metin kisalt ya da max_pages'i artir.")
        sys.exit(1)


if __name__ == "__main__":
    main()
