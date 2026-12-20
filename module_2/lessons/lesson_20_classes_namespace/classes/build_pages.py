"""Збирає сторінки класів для інтерактивної карти.

    python build_pages.py

Що робить:
  1. для кожного класу з spec.py виконує приклади й бере справжній вивід;
  2. бере з Python ієрархію (MRO) і протоколи collections.abc;
  3. пише classes/<slug>.html і classes/index.html;
  4. вставляє «картину зверху» (огляд усіх класів) у ../classes_object_map.html
     між мітками <!-- CLASS-OVERVIEW:START --> і <!-- CLASS-OVERVIEW:END -->.
"""
import ast
import collections.abc as abc
import contextlib
import html
import io
import pathlib
import re
import sys
import traceback
import warnings

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from spec import CLASSES, FAMILIES, OWN  # noqa: E402
from explain import WHY  # noqa: E402
from arch import STEPS, SOLID, PATTERNS  # noqa: E402

TO_MODULE = "../../../"          # з classes/ до кореня module_2
MAP_TO_MODULE = "../../"         # з lesson_20/ до кореня module_2
KIND = {"mut": "змінює", "new": "нове", "info": "дані", "create": "створення", "none": "помилка / пастка"}
PROTOCOLS = [
    ("Iterable", abc.Iterable), ("Iterator", abc.Iterator), ("Generator", abc.Generator),
    ("Container", abc.Container), ("Sized", abc.Sized), ("Collection", abc.Collection),
    ("Sequence", abc.Sequence), ("MutableSequence", abc.MutableSequence),
    ("Mapping", abc.Mapping), ("MutableMapping", abc.MutableMapping),
    ("Set", abc.Set), ("MutableSet", abc.MutableSet), ("Hashable", abc.Hashable),
    ("Callable", abc.Callable), ("Awaitable", abc.Awaitable),
    ("ContextManager", contextlib.AbstractContextManager),
]
SLUG_BY_NAME = {}
for c in CLASSES:
    SLUG_BY_NAME.setdefault(c["slug"], c["slug"])
NAME_TO_SLUG = {"object": "object", "type": "type", "int": "int", "bool": "bool", "float": "float", "str": "str",
                "list": "list", "tuple": "tuple", "range": "range", "dict": "dict", "set": "set", "frozenset": "frozenset",
                "Counter": "Counter", "defaultdict": "defaultdict", "OrderedDict": "OrderedDict", "deque": "deque",
                "BaseException": "BaseException", "Exception": "Exception", "ValueError": "ValueError",
                "TypeError": "TypeError", "LookupError": "LookupError", "KeyError": "LookupError",
                "IndexError": "LookupError", "StopIteration": "StopIteration", "AttributeError": "AttributeError",
                "NotImplementedError": "NotImplementedError", "Iterable": "Iterable", "Iterator": "Iterator",
                "Generator": "Generator", "TestCase": "TestCase", "Mock": "Mock", "Thread": "Thread",
                "partial": "partial", "property": "property", "classmethod": "classmethod",
                "staticmethod": "staticmethod", "cached_property": "cached_property", "function": "function",
                "method": "method", "module": "module", "ABCMeta": "ABC", "ABC": "ABC", "generator": "generator", "list_iterator": "list_iterator", "map": "map_zip"}
E = html.escape


def run_example(setup: str, code: str) -> str:
    """Виконує приклад як консоль Python: друк + значення останнього виразу або виняток."""
    ns: dict = {"__name__": "__main__"}
    buf = io.StringIO()
    with contextlib.redirect_stdout(buf), warnings.catch_warnings():
        warnings.simplefilter("ignore")
        try:
            with contextlib.redirect_stdout(io.StringIO()):   # вивід спільного коду не показуємо
                exec(compile(setup, "<setup>", "exec"), ns)
            tree = ast.parse(code)
            last = tree.body[-1] if tree.body and isinstance(tree.body[-1], ast.Expr) else None
            if last is not None:
                tree.body = tree.body[:-1]
            exec(compile(tree, "<example>", "exec"), ns)
            if last is not None:
                value = eval(compile(ast.Expression(last.value), "<expr>", "eval"), ns)
                if value is not None:
                    print(repr(value))
        except Exception as exc:  # noqa: BLE001 — показуємо будь-який виняток, як консоль
            if isinstance(exc, SyntaxError):
                raise
            print(f"{type(exc).__name__}: {exc}")
    out = buf.getvalue().rstrip("\n")
    out = re.sub(r" at 0x[0-9a-f]+", " at 0x…", out)
    out = re.sub(r"id='\d+'", "id='…'", out)
    return out or "(нічого не виведено)"


def class_facts(expr):
    if not expr:
        return None, [], []
    cls = eval(expr)
    mro = [k.__name__ for k in cls.__mro__] if isinstance(cls, type) else []
    protos = []
    if isinstance(cls, type):
        for name, proto in PROTOCOLS:
            try:
                if issubclass(cls, proto) and cls is not proto:
                    protos.append(name)
            except TypeError:
                pass
    return cls, mro, protos


CSS = """
:root{--bg:#f7f7f5;--card:#fff;--ink:#1f2328;--muted:#6a737d;--line:#d0d7de;--mut:#d9480f;--new:#2b8a3e;--info:#1c6ed6;--create:#6741d9;--none:#c92a2a}
code,pre{font-variant-ligatures:none;font-feature-settings:"liga" 0,"calt" 0}
*{box-sizing:border-box}body{margin:0;font:15px/1.55 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif;background:var(--bg);color:var(--ink)}
a{color:#1c6ed6}code,.mono,pre{font-family:ui-monospace,"Cascadia Code",Consolas,monospace;font-size:.92em}
header{padding:16px 28px 6px}.crumbs{font-size:13.5px;color:var(--muted)}.crumbs a{text-decoration:none}
h1{margin:6px 0 4px;font-size:26px}h2{font-size:18px;margin:22px 0 8px}.wrap{padding:0 28px 40px;max-width:1180px}
.fam{display:inline-block;color:#fff;border-radius:12px;padding:1px 10px;font-size:12.5px;font-weight:600}
.card{background:var(--card);border:1px solid var(--line);border-radius:10px;padding:14px 18px;margin:12px 0}
.lead{font-size:16px}.grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}@media(max-width:900px){.grid2{grid-template-columns:1fr}}
.box{border-radius:8px;padding:10px 14px;font-size:14.5px}.box.when{background:#ebfbee;border:1px solid #b2f2bb}.box.trap{background:#fff5f5;border:1px solid #ffc9c9}
.box b.t{display:block;margin-bottom:2px}
.chain{display:flex;flex-wrap:wrap;gap:4px;align-items:center}.chain .step{padding:2px 9px;border-radius:6px;background:#eef4ff;border:1px solid #bac8ff;text-decoration:none;color:inherit}
.chain .step.me{background:#4c6ef5;color:#fff;border-color:#4c6ef5;font-weight:700}.chain .arrow{color:var(--muted)}
.chip{display:inline-block;margin:2px 4px 2px 0;padding:1px 8px;border-radius:6px;background:#f1f3f5;font-family:ui-monospace,Consolas,monospace;font-size:13px}
.tag{display:inline-block;padding:0 7px;border-radius:10px;font-size:12px;color:#fff;font-weight:600;white-space:nowrap}
.tag.mut{background:var(--mut)}.tag.new{background:var(--new)}.tag.info{background:var(--info)}.tag.create{background:var(--create)}.tag.none{background:var(--none)}
.m{border:1px solid var(--line);border-radius:10px;margin:10px 0;overflow:hidden;background:#fff}
.m-head{display:flex;gap:10px;align-items:center;padding:8px 14px;background:#f8f9fa;border-bottom:1px solid var(--line)}
.m-head code{font-size:15px;font-weight:700}.m-body{padding:10px 14px}.m-body p{margin:0 0 8px}
.ex{display:grid;grid-template-columns:1fr 1fr;gap:8px}@media(max-width:900px){.ex{grid-template-columns:1fr}}
pre{margin:0;border-radius:8px;padding:9px 12px;white-space:pre-wrap;word-break:break-word;font-size:13.5px}
pre.code{background:#f6f8fa;border:1px solid #eaecef}pre.out{background:#1e1e1e;color:#e6e6e6}pre.out.err{color:#ff8787}
.lbl{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em;margin-bottom:2px}
.why{margin-top:8px;padding:8px 12px;background:#fff9db;border-left:4px solid #fab005;border-radius:6px;font-size:14.5px}
.nav{display:flex;justify-content:space-between;gap:10px;margin-top:22px;font-size:14px}
.legend{display:flex;flex-wrap:wrap;gap:12px;font-size:13px;color:var(--muted);align-items:center}
.ov{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}
.ov .famcard{border:1px solid var(--line);border-top:5px solid var(--c);border-radius:10px;background:#fff;padding:10px 12px}
.ov .famcard h3{margin:0;font-size:15.5px}.ov .famcard .sub{font-size:12.5px;color:var(--muted);margin-bottom:6px}
.ov a.cl{display:inline-block;margin:3px 4px 3px 0;padding:2px 9px;border-radius:7px;border:1px solid var(--c);color:var(--ink);text-decoration:none;font-family:ui-monospace,Consolas,monospace;font-size:13px;background:#fff}
.ov a.cl:hover{background:var(--c);color:#fff}.ov a.own{font-family:inherit;border-style:dashed}
"""


def tag(kind):
    return f'<span class="tag {kind}">{KIND[kind]}</span>'


def fam_of(key):
    return next(f for f in FAMILIES if f[0] == key)


def link_for_name(name, here_slug):
    slug = NAME_TO_SLUG.get(name)
    cls = "step me" if slug == here_slug else "step"
    if slug and slug != here_slug:
        return f'<a class="{cls}" href="{slug}.html">{E(name)}</a>'
    return f'<span class="{cls}">{E(name)}</span>'


def render_page(c, idx, order):
    fam = fam_of(c["family"])
    _, mro, protos = class_facts(c.get("cls"))
    setup = c.get("setup", "")
    methods_html = []
    why = WHY.get(c["slug"], [])
    if len(why) != len(c["methods"]):
        raise SystemExit(f'{c["slug"]}: пояснень {len(why)}, прикладів {len(c["methods"])}')
    for (sig, kind, text, code), expl in zip(c["methods"], why):
        out = run_example(setup, code)
        err = bool(re.match(r"^[A-Z]\w*(Error|Exception|Exit|Iteration|Interrupt)\b", out.split("\n")[-1]))
        methods_html.append(f"""
<div class="m"><div class="m-head"><code>{E(sig)}</code>{tag(kind)}</div>
<div class="m-body"><p>{text}</p>
<div class="ex"><div><div class="lbl">код</div><pre class="code">{E(code)}</pre></div>
<div><div class="lbl">вивід Python</div><pre class="out{' err' if err else ''}">{E(out)}</pre></div></div>
<div class="why"><b>Що сталося і чому.</b> {expl}</div></div></div>""")
    chain = '<span class="arrow">→</span>'.join(link_for_name(n, c["slug"]) for n in mro) if mro else '<span class="muted">це не клас, а модуль, декоратор чи функція-конструктор. Як це влаштовано, показано в прикладах нижче</span>'
    proto_html = "".join(f'<span class="chip">{p}</span>' for p in protos) or '<span class="muted">—</span>'
    setup_html = f'<div class="card"><div class="lbl">спільний код для прикладів на цій сторінці</div><pre class="code">{E(setup.rstrip())}</pre></div>' if setup.strip() else ""
    lessons = " · ".join(f'<a href="{TO_MODULE}{p}">{E(t)}</a>' for p, t in c["lessons"])
    related = " ".join(f'<a class="chip" href="{r}.html">{E(next(x["title"] for x in CLASSES if x["slug"] == r))}</a>' for r in c.get("related", []))
    import full_methods  # каталоги методів підвантажуються лише під час збирання
    cls_obj = eval(c["cls"]) if c.get("cls") else None
    full_html = full_methods.render(cls_obj, c["slug"], c["title"], run_example,
                                    lambda name: NAME_TO_SLUG.get(name))
    prev_c = order[idx - 1] if idx > 0 else None
    next_c = order[idx + 1] if idx + 1 < len(order) else None
    nav_prev = f'<a href="{prev_c["slug"]}.html">← {E(prev_c["title"])}</a>' if prev_c else "<span></span>"
    nav_next = f'<a href="{next_c["slug"]}.html">{E(next_c["title"])} →</a>' if next_c else "<span></span>"
    return f"""<!DOCTYPE html>
<html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>{E(c['title'])} — класи Python модуля 2</title><style>{CSS}{full_methods.CSS}</style></head>
<body><header>
<div class="crumbs"><a href="../classes_object_map.html">🧠 Карта класів</a> › <a href="../classes_object_map.html#groups">групування</a> › <span class="fam" style="background:{fam[3]}">{E(fam[1])}</span></div>
<h1><code>{E(c['title'])}</code></h1>
</header><div class="wrap">
<div class="card"><p class="lead">{c['about']}</p>
<div class="grid2"><div class="box when"><b class="t">Коли брати</b>{c['when']}</div><div class="box trap"><b class="t">⚠ Пастка</b>{c['trap']}</div></div></div>
<h2>Місце в ієрархії</h2>
<div class="card"><div class="lbl">порядок пошуку методів — <code>__mro__</code></div><div class="chain">{chain}</div>
<div class="lbl" style="margin-top:10px">виконує протоколи <code>collections.abc</code> (перевірено <code>issubclass</code>)</div>{proto_html}</div>
<h2>Головне: з чого почати</h2>
<p class="muted">Найважливіше про клас з поясненням «що сталося». Повний список усіх методів — <a href="#all">нижче</a>.</p>
<div class="legend">Що метод робить: {tag('mut')} сам об'єкт {tag('new')} повертає новий {tag('info')} лише читає / відповідає {tag('create')} створює {tag('none')} показує помилку або пастку; червоний вивід — виняток</div>
{setup_html}
{''.join(methods_html)}
{full_html}
<h2>Де в курсі</h2><div class="card">{lessons}</div>
{f'<h2>Схожі класи</h2><div class="card">{related}</div>' if related else ''}
<div class="nav">{nav_prev}<a href="../classes_object_map.html#groups">усі класи</a>{nav_next}</div>
<p class="muted" style="font-size:12.5px;margin-top:18px">Вивід згенеровано запуском прикладів на Python {sys.version.split()[0]} (<code>classes/build_pages.py</code>). Адреси в пам'яті замінено на <code>0x…</code>.</p>
</div></body></html>
"""


def overview(prefix_pages, prefix_module):
    cards = []
    for key, name, sub, color in FAMILIES:
        items = [c for c in CLASSES if c["family"] == key]
        links = "".join(f'<a class="cl" href="{prefix_pages}{c["slug"]}.html">{E(c["title"].split(" (")[0])}</a>' for c in items)
        cards.append(f'<div class="famcard" style="--c:{color}"><h3>{E(name)}</h3><div class="sub">{E(sub)}</div>{links}</div>')
    own = "".join(f'<a class="cl own" href="{prefix_module}{p}" title="{E(t)}">{E(n)}</a>' for n, p, t in OWN)
    cards.append(f'<div class="famcard" style="--c:#f08c00;grid-column:1/-1"><h3>Класи модуля 2 як патерни</h3><div class="sub">Order, Delivery, Passenger, Car, Dispatcher… — UML, пояснення і SOLID (файли .md поруч з уроками)</div>{own}</div>')
    return '<div class="ov">' + "".join(cards) + "</div>"


def arch_tab():
    """Вкладка «Архітектура»: кроки, SOLID, патерни — з виконаними прикладами."""
    def tools(items):
        return " ".join(f'<a class="chip" href="classes/{s}.html">{E(t)}</a>' if s else f'<span class="chip">{E(t)}</span>' for t, s in items)
    def card(x, color):
        out = run_example("", x["code"])
        err = bool(re.match(r"^[A-Z]\w*(Error|Exception)\b", out.split("\n")[-1]))
        md = f' · <a href="{MAP_TO_MODULE}{x["md"]}">UML і детальний розбір →</a>' if x.get("md") else ""
        return (f'<div class="ac" id="arch-{x["key"]}" style="--c:{color}"><h3>{E(x["title"])}</h3>'
                f'<p><b>Проблема.</b> {x["problem"]}</p>'
                f'<p><b>Чим у Python:</b> {tools(x["tools"])}</p>'
                f'<div class="ax"><div><div class="lbl">код</div><pre class="code">{E(x["code"])}</pre></div>'
                f'<div><div class="lbl">вивід Python</div><pre class="out{" err" if err else ""}">{E(out)}</pre></div></div>'
                f'<div class="why"><b>Що сталося і чому.</b> {x["why"]}{md}</div></div>')
    steps = "".join(f'<li><b>{E(t)}.</b> {d}</li>' for t, d in STEPS)
    toc_s = " ".join(f'<a class="chip" href="#arch-{x["key"]}">{E(x["title"].split(" (")[0])}</a>' for x in SOLID)
    toc_p = " ".join(f'<a class="chip" href="#arch-{x["key"]}">{E(x["title"].split(" (")[0])}</a>' for x in PATTERNS)
    css = (".arch h2{margin:18px 0 8px}.arch .ac{border:1px solid var(--line);border-left:5px solid var(--c);border-radius:10px;background:#fff;padding:12px 16px;margin:12px 0}"
           ".arch .ac h3{margin:0 0 6px}.arch .ac p{margin:4px 0}.arch .ax{display:grid;grid-template-columns:1.2fr 1fr;gap:8px;margin-top:8px}"
           "@media(max-width:900px){.arch .ax{grid-template-columns:1fr}}.arch pre{margin:0;border-radius:8px;padding:9px 12px;white-space:pre-wrap;font-size:13.5px}"
           ".arch pre.code{background:#f6f8fa;border:1px solid #eaecef}.arch pre.out{background:#1e1e1e;color:#e6e6e6}.arch pre.out.err{color:#ff8787}"
           ".arch .lbl{font-size:11.5px;color:var(--muted);text-transform:uppercase;letter-spacing:.05em}"
           ".arch .why{margin-top:8px;padding:8px 12px;background:#fff9db;border-left:4px solid #fab005;border-radius:6px}"
           ".arch .chip{display:inline-block;margin:2px 4px 2px 0;padding:1px 8px;border-radius:6px;background:#f1f3f5;font-size:13px;text-decoration:none;color:inherit}"
           ".arch a.chip{border:1px solid #bac8ff;background:#eef4ff}.arch ol li{margin:4px 0}")
    return (f'<div class="card arch" id="view-arch" hidden><style>{css}</style>'
            f'<h2 style="margin-top:0">🏗️ Як створити архітектуру: SOLID і патерни засобами Python</h2>'
            f'<p class="muted">Патерн — не мета, а відповідь на конкретну незручність. Для кожного принципу і патерну тут є проблема, '
            f'інструменти Python (клік веде на сторінку класу), приклад зі справжнім виводом і пояснення. Детальні UML-діаграми — у файлах уроків, '
            f'зміст — <a href="{MAP_TO_MODULE}class_diagrams_patterns.md">class_diagrams_patterns.md</a>.</p>'
            f'<h2>П\'ять кроків</h2><ol>{steps}</ol>'
            f'<p><b>SOLID:</b> {toc_s}</p><p><b>Патерни:</b> {toc_p}</p>'
            f'<h2>SOLID у Python</h2>{"".join(card(x, "#1c6ed6") for x in SOLID)}'
            f'<h2>Патерни в Python</h2>{"".join(card(x, "#ae3ec9") for x in PATTERNS)}</div>')


def md_to_html(page, where):
    """Сторінки відкривають у браузері, тому .md, для яких є HTML-версія (build_uml_html.py), ведуть на .html."""
    def repl(m):
        path, anchor = m.group(1), m.group(2) or ""
        target = (where / path).resolve()
        return f'href="{path[:-3]}.html{anchor}"' if target.with_suffix(".html").exists() else m.group(0)
    return re.sub(r'href="([^"#:]+\.md)(#[^"]*)?"', repl, page)


def main():
    order = [c for f in FAMILIES for c in CLASSES if c["family"] == f[0]]
    for i, c in enumerate(order):
        (HERE / f"{c['slug']}.html").write_text(md_to_html(render_page(c, i, order), HERE), encoding="utf-8")
    index = f"""<!DOCTYPE html><html lang="uk"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Усі класи Python модуля 2</title><style>{CSS}</style></head><body>
<header><div class="crumbs"><a href="../classes_object_map.html">🧠 Карта класів</a> › усі класи</div><h1>Усі класи Python, які ми використовуємо в модулі 2</h1>
<p class="muted">Клікни клас — відкриється сторінка з поясненням, ієрархією, методами і прикладами зі справжнім виводом.</p></header>
<div class="wrap">{overview('', TO_MODULE)}</div></body></html>"""
    (HERE / "index.html").write_text(md_to_html(index, HERE), encoding="utf-8")
    # картина зверху в інтерактивній карті
    mp = HERE.parent / "classes_object_map.html"
    s = mp.read_text(encoding="utf-8")
    block = (f'<!-- CLASS-OVERVIEW:START -->\n<div class="card" id="view-groups" hidden>\n'
             f'<h2 style="margin:0 0 4px">📚 Усі класи модуля 2, згруповані за родинами</h2>\n'
             f'<p class="muted" style="margin:0 0 10px">{len(CLASSES)} класів Python і власні класи модуля. Клікни клас — відкриється його сторінка: пояснення, ієрархія, методи, приклади зі справжнім виводом. '
             f'Або відкрий <a href="classes/index.html">список усіх класів</a>.</p>\n'
             f'<style>.ov{{display:grid;grid-template-columns:repeat(auto-fill,minmax(250px,1fr));gap:12px}}'
             f'.ov .famcard{{border:1px solid var(--line);border-top:5px solid var(--c);border-radius:10px;background:#fff;padding:10px 12px}}'
             f'.ov .famcard h3{{margin:0;font-size:15.5px}}.ov .famcard .sub{{font-size:12.5px;color:var(--muted);margin-bottom:6px}}'
             f'.ov a.cl{{display:inline-block;margin:3px 4px 3px 0;padding:2px 9px;border-radius:7px;border:1px solid var(--c);color:var(--ink);text-decoration:none;font-family:ui-monospace,Consolas,monospace;font-size:13px;background:#fff}}'
             f'.ov a.cl:hover{{background:var(--c);color:#fff}}.ov a.own{{font-family:inherit;border-style:dashed}}</style>\n'
             f'{overview("classes/", MAP_TO_MODULE)}\n</div>\n{arch_tab()}\n<!-- CLASS-OVERVIEW:END -->')
    if "<!-- CLASS-OVERVIEW:START -->" in s:
        s = re.sub(r"<!-- CLASS-OVERVIEW:START -->.*?<!-- CLASS-OVERVIEW:END -->", lambda m: block, s, flags=re.S)
    else:
        raise SystemExit('у classes_object_map.html немає міток CLASS-OVERVIEW')
    mp.write_text(md_to_html(s, mp.parent), encoding="utf-8")
    print(f"сторінок: {len(order)} + index.html; огляд вставлено в {mp.name}")


if __name__ == "__main__":
    main()
