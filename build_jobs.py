#!/usr/bin/env python3
"""jobs.json から求人詳細ページ（public/jobs/*.html）、sitemap.xml、robots.txt を生成する。
使い方: python3 build_jobs.py   （このフォルダで実行）
"""
import json, html, datetime, pathlib, re

ROOT = pathlib.Path(__file__).resolve().parent
PUB = ROOT / "public"
JOBS = PUB / "jobs"
data = json.loads((ROOT / "jobs.json").read_text(encoding="utf-8"))
SITE = data["site_url"].rstrip("/")
VALID_THROUGH = data["valid_through"]
TODAY = datetime.date.today().isoformat()
GA_ID = "G-C5Y43S5MNX"

GA_SNIPPET = f"""<!-- Google tag (gtag.js) -->
<script async src="https://www.googletagmanager.com/gtag/js?id={GA_ID}"></script>
<script>
  window.dataLayer = window.dataLayer || [];
  function gtag(){{dataLayer.push(arguments);}}
  gtag('js', new Date());
  gtag('config', '{GA_ID}');
</script>"""

FONTS = """<link rel="preconnect" href="https://fonts.googleapis.com">
<link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Shippori+Mincho:wght@400;500;600;700&family=Cormorant+Garamond:wght@300;400;500&family=Noto+Serif+JP:wght@300;400;500&display=swap" rel="stylesheet">"""

MENU = """<header>
  <button class="menu-toggle" id="menuToggle">MENU</button>
</header>
<div class="menu-overlay" id="menuOverlay"></div>
<aside class="menu-panel" id="menuPanel">
  <ul>
    <li><a href="../index.html#philosophy">想い<span class="en">Omoi</span></a></li>
    <li><a href="../stores/owari.html">終りの季節<span class="en">Owari no Kisetsu</span></a></li>
    <li><a href="../stores/kanjo.html">感情<span class="en">Kanjo</span></a></li>
    <li><a href="../stores/nebuka.html">根深<span class="en">Nebuka</span></a></li>
    <li><a href="../stores/sekijitsu.html">積日<span class="en">Sekijitsu</span></a></li>
    <li><a href="../stores/makimaki.html">makimaki<span class="en">Makimaki</span></a></li>
    <li><hr></li>
    <li class="menu-sub"><a href="../recruit.html">RECRUIT</a></li>
  </ul>
</aside>"""

FOOTER = """<footer>
  <div class="footer-tag">食を通じて、新しい文化をつくる。</div>
  <div class="footer-copy">&copy; 2026 &middot; Tokyo</div>
</footer>

<script>
  const menuToggle = document.getElementById('menuToggle');
  const menuOverlay = document.getElementById('menuOverlay');
  function toggleMenu() { document.body.classList.toggle('menu-open'); }
  menuToggle.addEventListener('click', toggleMenu);
  menuOverlay.addEventListener('click', toggleMenu);
  const observer = new IntersectionObserver((entries) => {
    entries.forEach((entry, i) => {
      if (entry.isIntersecting) {
        setTimeout(() => entry.target.classList.add('visible'), i * 80);
        observer.unobserve(entry.target);
      }
    });
  }, { threshold: 0.1 });
  document.querySelectorAll('.reveal').forEach(el => observer.observe(el));
</script>"""


def esc(s):
    return html.escape(s, quote=True)


def man(n):
    """300000 -> '30万円'"""
    return f"{n // 10000}万円"


def salary_text(role):
    if role["salary_max"]:
        return f"月給{man(role['salary_min'])}〜{man(role['salary_max'])}"
    return f"月給{man(role['salary_min'])}〜"


def ul(items):
    return "<ul>" + "".join(f"<li>{esc(i)}</li>" for i in items) + "</ul>"


def description_html(store, role):
    """JSON-LD の description（ページ本文と同じ内容を HTML で）"""
    parts = [
        f"<p>{esc(store['name'])}（{esc(store['area'])}）で{esc(role['title'])}を募集します。{esc(role['summary'])}</p>",
        "<p><strong>仕事内容</strong></p>" + ul(role["duties"]),
        "<p><strong>応募資格</strong></p>" + ul(role["requirements"]),
        f"<p><strong>給与</strong> {esc(salary_text(role))}"
        + (f"（{esc(role['trial'])}）" if role.get("trial") else "")
        + "。経験・能力・前職給与を考慮して決定します。</p>",
        f"<p><strong>勤務地</strong> {esc(store['region'] + store['locality'] + store['street'])}（{esc(store['access'])}）</p>",
        f"<p><strong>勤務時間</strong> {esc(store['hours'])}</p>",
        f"<p><strong>休日・休暇</strong> {esc(store['holidays'])}</p>",
        "<p><strong>待遇・福利厚生</strong></p>" + ul(store["benefits"]),
        f"<p><strong>お店について</strong> {esc(store['concept'])}</p>",
        f"<p><strong>募集者</strong> {esc(store['company'])}／受動喫煙対策: {esc(store['smoking'])}</p>",
    ]
    return "".join(parts)


def json_ld(store, role, url):
    value = {"@type": "QuantitativeValue", "minValue": role["salary_min"], "unitText": "MONTH"}
    if role["salary_max"]:
        value["maxValue"] = role["salary_max"]
    d = {
        "@context": "https://schema.org/",
        "@type": "JobPosting",
        "title": role["title"],
        "description": description_html(store, role),
        "identifier": {"@type": "PropertyValue", "name": "shimba.tokyo", "value": role["slug"]},
        "datePosted": store["date_posted"],
        "validThrough": f"{VALID_THROUGH}T23:59:59+09:00",
        "employmentType": "FULL_TIME",
        "hiringOrganization": {
            "@type": "Organization",
            "name": store["company"],
            "sameAs": f"{SITE}/{store['page'].replace('.html', '')}",
        },
        "jobLocation": {
            "@type": "Place",
            "address": {
                "@type": "PostalAddress",
                "streetAddress": store["street"],
                "addressLocality": store["locality"],
                "addressRegion": store["region"],
                "postalCode": store["postal_code"],
                "addressCountry": "JP",
            },
        },
        "baseSalary": {"@type": "MonetaryAmount", "currency": "JPY", "value": value},
        "workHours": store["hours"],
        "jobBenefits": "、".join(store["benefits"]),
        "industry": "飲食業",
        "directApply": False,
        "url": url,
    }
    return json.dumps(d, ensure_ascii=False, indent=2)


def page(store_key, store, role):
    url = f"{SITE}/jobs/{role['slug']}"
    board = store["board_url"] + role["board_path"]
    title = f"{role['title']}募集｜{store['name']}（{store['area']}）｜採用情報"
    desc = f"{store['name']}（{store['area']}）の{role['title']}を募集。{salary_text(role)}、{store['holidays'].split('、')[0]}。{role['summary']}"[:150]
    dl = [
        ("雇用形態", "正社員"),
        ("給与", salary_text(role) + (f"<br><small>{esc(role['trial'])}</small>" if role.get("trial") else "") + "<br><small>経験・能力・前職給与を考慮して決定します</small>"),
        ("勤務地", f"{esc(store['region'])}{esc(store['locality'])}{esc(store['street'])}<br><small>{esc(store['access'])}</small>"),
        ("勤務時間", esc(store["hours"])),
        ("休日・休暇", esc(store["holidays"])),
        ("待遇・福利厚生", ul(store["benefits"])),
        ("応募資格", ul(role["requirements"])),
        ("受動喫煙対策", esc(store["smoking"])),
        ("募集者", esc(store["company"])),
        ("掲載日", esc(store["date_posted"])),
    ]
    dl_html = "".join(f"<div class=\"row\"><dt>{esc(k)}</dt><dd>{v}</dd></div>" for k, v in dl)
    career = f"<p class=\"career\">昇給の実例: {esc(store['career_example'])}</p>" if store.get("career_example") else ""
    return f"""<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
{GA_SNIPPET}
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>{esc(title)}</title>
<meta name="description" content="{esc(desc)}">
<link rel="canonical" href="{url}">
<meta property="og:title" content="{esc(title)}">
<meta property="og:description" content="{esc(desc)}">
<meta property="og:url" content="{url}">
<meta property="og:type" content="website">
{FONTS}
<link rel="stylesheet" href="jobs.css">
<script type="application/ld+json">
{json_ld(store, role, url)}
</script>
</head>
<body>

{MENU}

<main>
<div class="job-hero">
  <div class="job-hero-inner">
    <div class="eyebrow">Recruit &mdash; {esc(store['en'])}</div>
    <h1>{esc(role['title'])}</h1>
    <p class="job-sub"><a href="../{store['page']}">{esc(store['name'])}</a>／{esc(store['area'])}</p>
    <div class="job-salary">{esc(salary_text(role))}<span>正社員</span></div>
    <a class="apply-btn" href="{esc(board)}" target="_blank" rel="noopener">応募する<small>求人飲食店ドットコムの応募画面へ</small></a>
  </div>
</div>

<section class="job-body">
  <div class="job-inner">
    <div class="block reveal">
      <h2>仕事内容</h2>
      <p>{esc(role['summary'])}</p>
      {ul(role['duties'])}
    </div>
    <div class="block reveal">
      <h2>こんな方を歓迎します</h2>
      {ul(role['welcome'])}
    </div>
    <div class="block reveal">
      <h2>募集要項</h2>
      <dl class="spec">{dl_html}</dl>
    </div>
    <div class="block reveal">
      <h2>お店と働く環境について</h2>
      <p>{esc(store['concept'])}</p>
      <p>{esc(store['culture'])}</p>
      {career}
    </div>
    <div class="block cta reveal">
      <a class="apply-btn" href="{esc(board)}" target="_blank" rel="noopener">応募する<small>求人飲食店ドットコムの応募画面へ</small></a>
      <p class="back"><a href="../recruit.html#{store_key}">採用情報の一覧へ戻る</a></p>
    </div>
  </div>
</section>
</main>

{FOOTER}

</body>
</html>
"""


def main():
    JOBS.mkdir(exist_ok=True)
    urls = []
    for key, store in data["stores"].items():
        for role in store["roles"]:
            out = JOBS / f"{role['slug']}.html"
            out.write_text(page(key, store, role), encoding="utf-8")
            urls.append((f"{SITE}/jobs/{role['slug']}", TODAY))
            print("wrote", out.relative_to(ROOT))
    # sitemap
    static = [("/", "1.0"), ("/recruit", "0.9")] + [(f"/stores/{s}", "0.7") for s in ["owari", "kanjo", "nebuka", "sekijitsu", "makimaki"]]
    items = [f"  <url><loc>{SITE}{p}</loc><lastmod>{TODAY}</lastmod><priority>{pr}</priority></url>" for p, pr in static]
    items += [f"  <url><loc>{u}</loc><lastmod>{d}</lastmod><priority>0.8</priority></url>" for u, d in urls]
    (PUB / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "\n".join(items) + "\n</urlset>\n",
        encoding="utf-8",
    )
    (PUB / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    print("wrote public/sitemap.xml, public/robots.txt")


if __name__ == "__main__":
    main()
