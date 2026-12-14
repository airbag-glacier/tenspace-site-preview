# -*- coding: utf-8 -*-
"""Build the language versions of the TENSPACE homepage.

Usage:  python -I build/i18n.py          (needs: pip install beautifulsoup4)

index.html (English) is the template. es/, fr/ and pt-br/ are written by hand and only get the language
menu and language links. Every other language is generated from index.html with build/i18n/<code>.json,
which maps each English string to its translation; a string without one stays English and is listed."""
import copy, json, os, re, sys
from bs4 import BeautifulSoup, Comment, NavigableString, Tag
from bs4.dammit import EntitySubstitution
from bs4.formatter import HTMLFormatter

PLAIN = HTMLFormatter(entity_substitution=EntitySubstitution.substitute_xml, void_element_close_prefix="",
                      )
PLAIN.attributes = lambda tag: tag.attrs.items()          # keep the attribute order of the source
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = "https://touchigh.github.io/tenspace/"
TODAY = "2026-12-14"

# folder, hreflang, menu label, button label, og:locale  -- in menu order
TABLE = [
    ("zh-cn", "zh-CN", "简体中文", "简", "zh_CN"),
    ("", "en", "English", "EN", "en_US"),
    ("zh-tw", "zh-TW", "繁體中文", "繁", "zh_TW"),
    ("ja", "ja", "日本語", "JA", "ja_JP"),
    ("ko", "ko", "한국어", "KO", "ko_KR"),
    ("th", "th", "ไทย", "TH", "th_TH"),
    ("vi", "vi", "Tiếng Việt", "VI", "vi_VN"),
    ("id", "id", "Bahasa Indonesia", "ID", "id_ID"),
    ("ms", "ms", "Bahasa Melayu", "MS", "ms_MY"),
    ("hi", "hi", "हिन्दी", "HI", "hi_IN"),
    ("fil", "tl", "Filipino", "FIL", "fil_PH"),
    ("es", "es", "Español", "ES", "es_LA"),
    ("fr", "fr", "Français", "FR", "fr_FR"),
    ("de", "de", "Deutsch", "DE", "de_DE"),
    ("pt-br", "pt-BR", "Português", "PT", "pt_BR"),
    ("ar", "ar", "العربية", "AR", "ar_AR"),
    ("ru", "ru", "Русский", "RU", "ru_RU"),
]
HAND = ["", "es", "fr", "pt-br"]
GENERATED = [t[0] for t in TABLE if t[0] not in HAND]
LANG_LABEL = {"": "Language", "es": "Idioma", "fr": "Langue", "pt-br": "Idioma"}
INLINE = {"a", "span", "b", "strong", "em", "br", "small", "sup", "sub", "abbr", "code", "i", "time", "svg"}
ATTRS = ["alt", "aria-label", "title", "placeholder"]
METAS = {"description", "og:title", "og:description", "twitter:title", "twitter:description"}
LD_KEYS = {"name", "description", "text"}
KEEP = {"TENSPACE", "Facebook", "Instagram", "LinkedIn", "TikTok", "WhatsApp", "English"}
EXTRA = ["Language"]
PLACEHOLDER_NOTE = re.compile(r"\s*\[Add [^\]]*\]")      # editor's note left in the English FAQ; not translated

def path_of(folder): return os.path.join(ROOT, folder, "index.html")
def url_of(folder): return BASE + (folder + "/" if folder else "")
def read(folder): return open(path_of(folder), encoding="utf-8").read()
def write(folder, text):
    os.makedirs(os.path.dirname(path_of(folder)), exist_ok=True)
    open(path_of(folder), "w", encoding="utf-8", newline="\n").write(text)

def norm(s): return re.sub(r"\s+", " ", PLACEHOLDER_NOTE.sub("", s)).strip()
def wanted(s): return s not in KEEP and "@" not in s.split(" ")[0] and bool(re.search(r"[A-Za-z]{2,}", re.sub(r"\{/?(\d+|br)\}", " ", s)))

# ---------- text units ----------
def skipped(el): return "langsw" in el.get("class", []) or el.find(class_="langsw", recursive=False) is not None
def inline_only(el): return all(c.name in INLINE and inline_only(c) for c in el.find_all(True, recursive=False))
def units(root):
    for c in list(root.children):
        if isinstance(c, Comment): continue
        if isinstance(c, NavigableString):
            if c.strip(): yield c
        elif c.name in ("script", "style", "svg") or skipped(c): continue
        elif inline_only(c) and len([x for x in c.find_all(True, recursive=False)]) == 0:
            if c.get_text().strip(): yield c
        else:
            yield from units(c)

# ---------- shared parts of every page ----------
CSS = """
/* language menu */
.langsw{position:relative}
.langsw summary{list-style:none;cursor:pointer;display:inline-flex;align-items:center;gap:6px;min-height:44px;padding:0 10px;font-weight:600}
.langsw summary::-webkit-details-marker{display:none}.langsw summary:after{content:"▾"}
.langsw ul{position:absolute;right:0;top:100%;z-index:30;list-style:none;margin:0;padding:6px 0;background:#fff;border:1px solid #C9D0DC;border-radius:10px;box-shadow:0 12px 32px rgba(32,40,79,.16);min-width:190px;max-height:min(70vh,520px);overflow-y:auto;overscroll-behavior:contain}
.langsw li a{display:block;padding:8px 16px;text-decoration:none;white-space:nowrap}.langsw li a:hover{background:#EEF1F6}.langsw li a[aria-current]{font-weight:700}
html:lang(zh-CN) body>div{font-family:Archivo,"PingFang SC","Microsoft YaHei","Noto Sans SC",sans-serif!important}
html:lang(zh-TW) body>div{font-family:Archivo,"PingFang TC","Microsoft JhengHei","Noto Sans TC",sans-serif!important}
html:lang(ja) body>div{font-family:Archivo,"Hiragino Sans","Yu Gothic UI",Meiryo,"Noto Sans JP",sans-serif!important}
html:lang(ko) body>div{font-family:Archivo,"Apple SD Gothic Neo","Malgun Gothic","Noto Sans KR",sans-serif!important;word-break:keep-all;overflow-wrap:anywhere}
html:lang(th) body>div{font-family:Archivo,Thonburi,"Leelawadee UI","Noto Sans Thai",sans-serif!important}
html:lang(hi) body>div{font-family:Archivo,"Kohinoor Devanagari","Nirmala UI","Noto Sans Devanagari",sans-serif!important}
html:lang(ru) body>div{font-family:"Segoe UI","Helvetica Neue",Arial,"Noto Sans",sans-serif!important}
html:lang(ar) body>div{font-family:"Geeza Pro","Segoe UI",Tahoma,"Noto Sans Arabic",Arial,sans-serif!important}
html:lang(zh-CN) h1,html:lang(zh-CN) h2,html:lang(zh-TW) h1,html:lang(zh-TW) h2,html:lang(ja) h1,html:lang(ja) h2,html:lang(ko) h1,html:lang(ko) h2{line-height:1.25!important;letter-spacing:0!important;text-wrap:balance}
html:lang(th) h1,html:lang(th) h2,html:lang(th) h3,html:lang(hi) h1,html:lang(hi) h2,html:lang(hi) h3,html:lang(vi) h1,html:lang(vi) h2,html:lang(ar) h1,html:lang(ar) h2,html:lang(ar) h3{line-height:1.4!important;letter-spacing:0!important}
html:lang(de) h1,html:lang(de) h2,html:lang(de) h3,html:lang(ru) h1,html:lang(ru) h2,html:lang(ru) h3{overflow-wrap:break-word}
@media(max-width:600px){html:lang(de) h1,html:lang(de) h2,html:lang(de) h3,html:lang(ru) h1,html:lang(ru) h2,html:lang(ru) h3{hyphens:auto}}
html:lang(ja) h1,html:lang(ja) h2{word-break:auto-phrase}
html:lang(de) p,html:lang(de) li,html:lang(de) span,html:lang(ru) p,html:lang(ru) li,html:lang(ru) span{hyphens:auto}
html[dir=rtl] *{letter-spacing:0!important}
html[dir=rtl] .langsw ul{right:auto;left:0}
html[dir=rtl] aside span[style*="text-align: right"]{text-align:left!important}
html[dir=rtl] ul[style*="padding-left"]{padding-left:0!important;padding-right:20px!important}
"""
CSS_MARK = "/* language menu */"

def menu(folder, label):
    here = "../" if folder else ""
    items = ""
    for f, hl, name, _, _ in TABLE:
        href = (here + (f + "/" if f else "")) or "./"
        cur = ' aria-current="true"' if f == folder else ""
        items += f'<li><a{cur} href="{href}" hreflang="{hl}" lang="{hl}">{name}</a></li>'
    row = [t for t in TABLE if t[0] == folder][0]
    return (f'<nav aria-label="{label}"><details class="langsw"><summary aria-label="{label}: {row[2]}">{row[3]}</summary>'
            f'<ul>{items}</ul></details></nav>')

ALTERNATES = "".join(f'<link rel="alternate" hreflang="{hl}" href="{url_of(f)}">' for f, hl, *_ in TABLE) + \
             f'<link rel="alternate" hreflang="x-default" href="{url_of("")}">'

def common(text, folder, label):
    """Language menu, hreflang links, og:locale alternates, WebSite inLanguage and CSS; safe to run again."""
    head_at = text.index("<header")
    text, n = text[:head_at], text[head_at:]
    n, count = re.subn(r"<nav aria-label=\"[^\"]*\"[^>]*>.*?</nav>", lambda m: menu(folder, label), n, count=1, flags=re.S)
    assert count == 1, folder
    text += n
    text, count = re.subn(r'(?:<link rel="alternate" hreflang="[^"]*" href="[^"]*">\s*)+', lambda m: ALTERNATES + "\n", text, count=1)
    assert count == 1, folder
    mine = [t for t in TABLE if t[0] == folder][0][4]
    others = "".join(f'<meta property="og:locale:alternate" content="{t[4]}">' for t in TABLE if t[0] != folder)
    text = re.sub(r'<meta property="og:locale:alternate" content="[^"]*">', "", text)
    text, count = re.subn(r'<meta property="og:locale" content="[^"]*">', lambda m: f'<meta property="og:locale" content="{mine}">' + others, text, count=1)
    assert count == 1, folder
    langs = json.dumps(["en"] + [t[1] for t in TABLE if t[1] != "en"])
    text = re.sub(r'("@type": "WebSite"[^<]*?"inLanguage": )\[[^\]]*\]', lambda m: m.group(1) + langs, text)
    if CSS_MARK not in text:
        text = text.replace("</style>", CSS + "</style>", 1)
    return text

# ---------- right-to-left ----------
TOK = r"[+≤<]?[A-Za-z0-9°][A-Za-z0-9.,/+×–\-°%@_’']*"
ISO = re.compile(TOK + r"(?: (?:[×–\-/+≤<] ?)?" + TOK + r")*")
def isolate(t):
    def f(m):
        x = m.group(0); core = x.rstrip(".,")
        return "⁦" + core + "⁩" + x[len(core):]
    return ISO.sub(f, t)

# ---------- generated languages ----------
def translate_page(template, folder, T, missing):
    hl = [t for t in TABLE if t[0] == folder][0][1]
    s = BeautifulSoup(template, "html.parser")
    def tr(x):
        k = norm(x)
        if k in T: return T[k]
        if wanted(k): missing.add(k)
        return None
    def keep_ws(old, new):
        return (" " if old[:1].isspace() else "") + new + (" " if old[-1:].isspace() else "")
    for u in list(units(s.body)):
        if isinstance(u, Tag):
            n = tr(u.get_text())
            if n is not None: u.string = n
            elif PLACEHOLDER_NOTE.search(u.get_text()): u.string = PLACEHOLDER_NOTE.sub("", u.get_text())
        else:
            n = tr(str(u))
            if n is not None: u.replace_with(NavigableString(keep_ws(str(u), n)))
    s.title.string = tr(s.title.string) or s.title.string
    for t in s.find_all(True):
        if t.find_parent(class_="langsw") or "langsw" in t.get("class", []): continue
        for a in ATTRS:
            if t.get(a):
                n = tr(t[a])
                if n: t[a] = n
        if t.name == "meta" and (t.get("name") or t.get("property")) in METAS:
            n = tr(t["content"])
            if n: t["content"] = n
    def ld(o, key=None):
        if isinstance(o, dict):
            r = {k: ld(v, k) for k, v in o.items()}
            if o.get("@type") in ("WebPage", "FAQPage"): r["inLanguage"] = hl
            return r
        if isinstance(o, list): return [ld(v, key) for v in o]
        if isinstance(o, str):
            if o == BASE: return url_of(folder)
            if key in LD_KEYS:
                n = tr(o)
                return n if n is not None else PLACEHOLDER_NOTE.sub("", o)
        return o
    for sc in s.find_all("script", type="application/ld+json"):
        j = json.loads(sc.string)
        if j["@type"] != "WebSite":          # WebSite keeps the site root URL
            j = ld(j)
        sc.string = json.dumps(j, ensure_ascii=False).replace("</", "<\\/")
    # relative links move one level up
    for t in s.find_all(True):
        for a in ("href", "src"):
            v = t.get(a)
            if v and v != "./" and not re.match(r"([a-z]+:|//|#|/)", v) and not t.find_parent(class_="langsw"): t[a] = "../" + v
    s.html["lang"] = hl
    if folder == "ar":
        s.html["dir"] = "rtl"
        for x in list(s.body.find_all(string=True)):
            if isinstance(x, Comment) or x.parent.name in ("script", "style") or x.find_parent(class_="langsw"): continue
            if re.search(r"[A-Za-z0-9]", x): x.replace_with(NavigableString(isolate(str(x))))
    s.find("link", rel="canonical")["href"] = url_of(folder)
    s.find("meta", property="og:url")["content"] = url_of(folder)
    return s.decode(formatter=PLAIN)

def source_strings():
    """English strings to translate, in page order."""
    out = []
    def add(x):
        k = norm(x)
        if wanted(k) and k not in out: out.append(k)
    s = BeautifulSoup(common(read(""), "", LANG_LABEL[""]), "html.parser")
    add(s.title.string)
    for m in s.find_all("meta"):
        if (m.get("name") or m.get("property")) in METAS: add(m["content"])
    for u in units(s.body): add(u.get_text() if isinstance(u, Tag) else str(u))
    for t in s.body.find_all(True):
        if t.find_parent(class_="langsw") or "langsw" in t.get("class", []): continue
        for a in ATTRS:
            if t.get(a): add(t[a])
    def walk(o, key=None):
        if isinstance(o, dict):
            for k, v in o.items(): walk(v, k)
        elif isinstance(o, list):
            for v in o: walk(v, key)
        elif isinstance(o, str) and key in LD_KEYS: add(o)
    for sc in s.find_all("script", type="application/ld+json"):
        j = json.loads(sc.string)
        if j["@type"] != "WebSite": walk(j)
    for x in EXTRA: add(x)
    return out

def machine_files():
    s = open(os.path.join(ROOT, "sitemap.xml"), encoding="utf-8").read()
    head = s[:s.index("<url>")]
    links = "".join(f'<xhtml:link rel="alternate" hreflang="{hl}" href="{url_of(f)}"/>' for f, hl, *_ in TABLE) + \
            f'<xhtml:link rel="alternate" hreflang="x-default" href="{url_of("")}"/>'
    order = HAND + GENERATED
    body = "\n".join(f"<url><loc>{url_of(f)}</loc><lastmod>{TODAY}</lastmod>{links}</url>" for f in order)
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8", newline="\n").write(head + body + "\n</urlset>\n")
    p = os.path.join(ROOT, "llms.txt")
    l = open(p, encoding="utf-8").read()
    pages = "## Pages\n" + "".join(f"- [{t[2]}]({url_of(t[0])})\n" for t in TABLE)
    l, n = re.subn(r"## Pages\n(?:- .*\n)+", lambda m: pages, l, count=1); assert n == 1
    open(p, "w", encoding="utf-8", newline="\n").write(l)

def main():
    for f in HAND:
        write(f, common(read(f), f, LANG_LABEL[f]))
    template = read("")
    for f in GENERATED:
        fp = os.path.join(ROOT, "build", "i18n", f + ".json")
        T = json.load(open(fp, encoding="utf-8")) if os.path.exists(fp) else {}
        missing = set()
        label = T.get("Language", "Language")
        write(f, common(translate_page(template, f, T, missing), f, label))
        if missing: print(f"missing translation [{f}]: {len(missing)} strings, e.g. {sorted(missing)[0][:60]!r}")
    machine_files()
    print(f"built: {len(TABLE)} language pages ({len(GENERATED)} generated)")

if __name__ == "__main__":
    main()
