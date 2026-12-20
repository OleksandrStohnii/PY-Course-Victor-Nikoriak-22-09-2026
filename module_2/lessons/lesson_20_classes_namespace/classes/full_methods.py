"""Розділ «Усі методи» на сторінці класу: повний список з dir() самого Python.

Опис і приклад кожного методу беруться з catalog/cat_*.py за класом, де метод ВИЗНАЧЕНО
(власник у MRO). Тому Counter.get описано один раз — у dict — і на сторінці Counter
показано з позначкою «успадковано від dict». Дандери — окремою таблицею з catalog/cat_dunders.py.
"""
import html
import importlib.util
import inspect
import pathlib
import re

HERE = pathlib.Path(__file__).resolve().parent
E = html.escape
KIND = {"mut": "змінює", "new": "нове", "info": "дані", "create": "створення", "none": "помилка / пастка"}
_CAT = None


def catalogs():
    global _CAT
    if _CAT is None:
        cat, dund = {}, {}
        for f in sorted((HERE / "catalog").glob("cat_*.py")):
            spec = importlib.util.spec_from_file_location(f.stem, f)
            mod = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(mod)
            for owner, methods in getattr(mod, "CATALOG", {}).items():
                cat.setdefault(owner, {}).update(methods)
            dund.update(getattr(mod, "DUNDERS", {}))
        _CAT = (cat, dund)
    return _CAT


def owner_key(o):
    return o.__qualname__ if o.__module__ == "builtins" else f"{o.__module__}.{o.__qualname__}"


def signature(obj, name):
    try:
        sig = str(inspect.signature(getattr(obj, name)))
        return re.sub(r"<([\w.]+) object at 0x[0-9a-f]+>", r"<\1>", sig)   # адреси в пам'яті змінюються між запусками
    except (TypeError, ValueError, AttributeError):
        return ""


def members(cls, slug):
    """[(ім'я, ключ власника, назва власника для показу)] — публічні і дандери окремо."""
    if slug == "itertools":
        import itertools
        return [(n, "itertools", "itertools") for n in dir(itertools) if not n.startswith("_")], []
    if not isinstance(cls, type):
        return [], []
    pub, dun = [], []
    for n in dir(cls):
        owner = next((b for b in cls.__mro__ if n in b.__dict__), None)
        if owner is None:
            continue
        row = (n, owner_key(owner), owner.__name__)
        if n.startswith("__") and n.endswith("__"):
            dun.append(row)
        elif not n.startswith("_"):
            pub.append(row)
    return pub, dun


def render(cls, slug, title, run_example, page_for):
    """HTML розділу; page_for(ім'я класу) → slug сторінки або None."""
    cat, dund = catalogs()
    pub, dun = members(cls, slug)
    if not pub and not dun:
        return ""
    target = __import__("itertools") if slug == "itertools" else cls
    cards, missing = [], []
    own_name = getattr(cls, "__name__", slug)
    for name, okey, oname in pub:
        entry = cat.get(okey, {}).get(name)
        sig = signature(target, name)
        inherited = ""
        if oname != own_name and slug != "itertools":
            p = page_for(oname)
            link = f'<a href="{p}.html"><code>{E(oname)}</code></a>' if p else f"<code>{E(oname)}</code>"
            inherited = f'<span class="inh">успадковано від {link}</span>'
        if not entry:
            missing.append(name)
            cards.append(f'<div class="fm" id="m-{E(name)}"><div class="fm-h"><code>{E(name)}{E(sig)}</code>{inherited}</div></div>')
            continue
        kind, text, code = entry
        out = run_example("", code)
        err = (kind == "none" and bool(re.search(r"^[A-Z]\w*(Error|Exception|SkipTest|InvalidOperation)\b", out, re.M))) or bool(re.match(r"^[A-Z]\w*(Error|Exception|Warning|Exit|Iteration|Interrupt|InvalidOperation|DivisionByZero|Overflow|Underflow|Inexact|Rounded|Clamped|Subnormal)\b", out.split("\n")[-1]))
        cards.append(
            f'<div class="fm" id="m-{E(name)}"><div class="fm-h"><code>{E(name)}{E(sig)}</code>'
            f'<span class="tag {kind}">{KIND[kind]}</span>{inherited}</div>'
            f'<p>{text}</p><div class="ex"><pre class="code">{E(code)}</pre>'
            f'<pre class="out{" err" if err else ""}">{E(out)}</pre></div></div>')
    toc = " ".join(f'<a class="chip" href="#m-{E(n)}">{E(n)}</a>' for n, _, _ in pub)
    label = "Усі функції модуля" if slug == "itertools" else "Усі методи й атрибути"
    parts = [f'<h2 id="all">{label} <code>{E(title.split(" (")[0])}</code> — {len(pub)}</h2>'
             f'<p class="muted">Повний список з <code>dir()</code> самого Python, без пропусків. '
             f'Для кожного — сигнатура, що робить, приклад і справжній вивід.</p>'
             f'<div class="card toc">{toc}</div>' + "".join(cards)] if pub else []
    if dun:
        rows = []
        for name, okey, oname in dun:
            text, how = dund.get(name, ("", ""))
            src = "" if oname == own_name else f' <span class="inh">з <code>{E(oname)}</code></span>'
            rows.append(f'<tr><td><code>{E(name)}</code>{src}</td><td><code>{E(how)}</code></td><td>{text}</td></tr>')
        parts.append(f'<h2 id="dunders">Спеціальні методи (дандери) — {len(dun)}</h2>'
                     f'<p class="muted">Їх не викликають напряму: Python викликає їх сам, коли ти пишеш оператор чи вбудовану функцію '
                     f'(колонка «як викликається»).</p>'
                     f'<table class="dt"><tr><th>метод</th><th>як викликається</th><th>що робить</th></tr>{"".join(rows)}</table>')
    return "".join(parts)


CSS = """
.fm{border:1px solid var(--line);border-radius:10px;margin:8px 0;background:#fff;padding:8px 14px}
.fm-h{display:flex;flex-wrap:wrap;gap:8px;align-items:center}.fm-h code{font-weight:700;font-size:14.5px}
.fm p{margin:6px 0}.fm .ex{display:grid;grid-template-columns:1fr 1fr;gap:8px}@media(max-width:900px){.fm .ex{grid-template-columns:1fr}}
.inh{font-size:12.5px;color:var(--muted);background:#f1f3f5;border-radius:6px;padding:0 7px}
.toc a.chip{text-decoration:none;color:inherit;border:1px solid #d0d7de;background:#fff}
table.dt{border-collapse:collapse;width:100%;font-size:14px;background:#fff}table.dt td,table.dt th{border:1px solid var(--line);padding:5px 8px;vertical-align:top;text-align:left}
table.dt th{background:#f6f8fa}
"""
