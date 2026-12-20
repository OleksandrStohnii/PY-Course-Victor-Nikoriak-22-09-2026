"""HTML-версії файлів з UML модуля 2: відкриваються в браузері, діаграми вже намальовані (SVG).

    pip install markdown playwright && playwright install chromium
    python build_uml_html.py --mermaid шлях/до/mermaid.min.js

mermaid.min.js (версія 11): https://cdn.jsdelivr.net/npm/mermaid@11/dist/mermaid.min.js

Для кожного .md зі списку FILES поруч пишеться .html з тією самою назвою.
Посилання між цими файлами переписуються з .md на .html; решта посилань не змінюється.
"""
import argparse
import html
import pathlib
import re

import markdown
from playwright.sync_api import sync_playwright

MODULE = pathlib.Path(__file__).resolve().parents[3]          # .../module_2
MAP = MODULE / "lessons/lesson_20_classes_namespace/classes_object_map.html"
FILES = [
    "class_diagrams_patterns.md",
    "solid_principles.md",
    "lessons/lesson_19_functions_first_class/pattern_01_callback.md",
    "lessons/lesson_19_functions_first_class/pattern_02_factory.md",
    "lessons/lesson_19_functions_first_class/pattern_03_decorator.md",
    "lessons/lesson_19_functions_first_class/pattern_04_pipeline.md",
    "lessons/lesson_19_functions_first_class/pattern_05_pure_functions.md",
    "lessons/lesson_20_classes_namespace/classes_mental_model.md",
    "lessons/lesson_20_classes_namespace/pattern_01_factory_method.md",
    "lessons/lesson_20_classes_namespace/pattern_02_service_aggregate.md",
    "lessons/lesson_20_classes_namespace/titanic_uml.md",
    "lessons/lesson_21_inheritance_polymorphism/pattern_01_template_method.md",
    "lessons/lesson_21_inheritance_polymorphism/pattern_02_mixin.md",
    "lessons/lesson_21_inheritance_polymorphism/pattern_03_composition.md",
    "lessons/lesson_21_inheritance_polymorphism/titanic_uml.md",
    "lessons/lesson_22_encapsulation_scope/cars_uml.md",
    "lessons/lesson_22_encapsulation_scope/pattern_01_state_machine.md",
    "lessons/lesson_24_property_decorators_dunder/cars_uml.md",
    "lessons/lesson_24_property_decorators_dunder/pattern_01_descriptor.md",
    "lessons/lesson_24_property_decorators_dunder/pattern_02_value_object.md",
    "lessons/lesson_24_property_decorators_dunder/pattern_03_strategy.md",
    "lessons/lesson_24_property_decorators_dunder/pattern_04_callable_object.md",
    "lessons/lesson_24_property_decorators_dunder/pattern_05_container.md",
    "lessons/lesson_25_iterators_advanced/pattern_01_iterator.md",
    "lessons/lesson_26_pytest_testing/pattern_01_dependency_injection.md",
    "lessons/lesson_29_practicum_data_structures/pattern_01_facade.md",
    "bonus/context_managers/pattern_context_manager.md",
    "bonus/module2_review/pattern_template_method_analytics.md",
]
DONE = {(MODULE / f).resolve() for f in FILES}

CSS = """
:root{--ink:#1f2328;--muted:#6a737d;--line:#d0d7de}
*{box-sizing:border-box}body{margin:0;background:#f7f7f5;color:var(--ink);font:16px/1.6 system-ui,-apple-system,"Segoe UI",Roboto,sans-serif}
.top{position:sticky;top:0;z-index:5;background:#1f2328;color:#fff;padding:8px 24px;font-size:14px;display:flex;gap:18px;flex-wrap:wrap}
.top a{color:#fff;text-decoration:none;opacity:.9}.top a:hover{opacity:1;text-decoration:underline}
main{max-width:1100px;margin:0 auto;padding:12px 28px 60px;background:#fff;border-left:1px solid var(--line);border-right:1px solid var(--line);min-height:100vh}
h1{font-size:28px;margin:18px 0 10px}h2{font-size:22px;margin:30px 0 10px;padding-bottom:4px;border-bottom:1px solid var(--line)}h3{font-size:18px;margin:22px 0 8px}
a{color:#1c6ed6}code,pre{font-variant-ligatures:none;font-feature-settings:"liga" 0,"calt" 0}
code{font-family:ui-monospace,"Cascadia Code",Consolas,monospace;font-size:.9em;background:#f1f3f5;padding:1px 5px;border-radius:5px}
pre{background:#f6f8fa;border:1px solid #eaecef;border-radius:8px;padding:12px 14px;overflow:auto;font-size:14px;line-height:1.45}pre code{background:none;padding:0}
blockquote{margin:12px 0;padding:6px 14px;border-left:4px solid #bac8ff;background:#f4f7ff;color:#334}
table{border-collapse:collapse;margin:12px 0;font-size:14.5px;display:block;overflow:auto}th,td{border:1px solid var(--line);padding:6px 10px;vertical-align:top}th{background:#f6f8fa}
.diagram{margin:14px 0;padding:12px;border:1px solid var(--line);border-radius:10px;background:#fff;overflow:auto;text-align:center}.diagram svg{max-width:100%;height:auto}
details.src{margin-top:6px;text-align:left;font-size:13px;color:var(--muted)}details.src pre{font-size:12.5px}
hr{border:0;border-top:1px solid var(--line);margin:24px 0}
.gen{color:var(--muted);font-size:12.5px;margin-top:30px}
"""


def slugify(text, sep):
    """Якорі як на GitHub: малі літери, без розділових знаків, пробіл → дефіс."""
    text = re.sub(r"<[^>]+>", "", text).strip().lower()
    text = re.sub(r"[^\w\- ]", "", text, flags=re.UNICODE)
    return text.replace(" ", sep)


def rel(target, start):
    return pathlib.Path(__import__("os").path.relpath(target, start)).as_posix()


def fix_links(body, src):
    def repl(m):
        href = m.group(1)
        if re.match(r"^[a-z]+:", href) or href.startswith("#"):
            return m.group(0)
        path, _, anchor = href.partition("#")
        if path.endswith(".md") and (src.parent / html.unescape(path)).resolve() in DONE:
            path = path[:-3] + ".html"
        return f'href="{path}{"#" + anchor if anchor else ""}"'
    return re.sub(r'href="([^"]+)"', repl, body)


def render(md_path, page):
    text = md_path.read_text(encoding="utf-8")
    blocks = []

    def keep(m):
        blocks.append(m.group(1))
        return f"\n\nMERMAIDBLOCK{len(blocks) - 1}\n\n"
    text = re.sub(r"```mermaid\n(.*?)```", keep, text, flags=re.S)
    # рядки цитати-шапки («> Урок … / > Як читати …») — кожен з нового рядка
    text = re.sub(r"^(>[^\n]*\S)\n(?=>[ ]?\S)", r"\1<br>\n", text, flags=re.M)
    body = markdown.markdown(text, extensions=["tables", "fenced_code", "sane_lists", "toc"],
                             extension_configs={"toc": {"slugify": slugify}})
    for i, code in enumerate(blocks):
        svg = page.evaluate("async ([id, c]) => (await mermaid.render(id, c)).svg", [f"m{i}", code])
        figure = (f'<div class="diagram">{svg}<details class="src"><summary>код діаграми (Mermaid)</summary>'
                  f'<pre><code>{html.escape(code)}</code></pre></details></div>')
        body = body.replace(f"<p>MERMAIDBLOCK{i}</p>", figure)
    body = fix_links(body, md_path)
    # у таблицях Markdown «|» всередині коду екранують як «\|»; GitHub прибирає «\», python-markdown — ні
    body = re.sub(r"<code>(.*?)</code>", lambda m: "<code>" + m.group(1).replace("\\|", "|") + "</code>", body, flags=re.S)
    title = re.search(r"<h1[^>]*>(.*?)</h1>", body, re.S)
    title = re.sub(r"<[^>]+>", "", title.group(1)) if title else md_path.stem
    to_index = rel(MODULE / "class_diagrams_patterns.html", md_path.parent)
    to_map = rel(MAP, md_path.parent)
    return (f'<!DOCTYPE html>\n<html lang="uk"><head><meta charset="utf-8">'
            f'<meta name="viewport" content="width=device-width, initial-scale=1"><title>{html.escape(title)}</title>'
            f'<style>{CSS}</style></head><body>'
            f'<nav class="top"><a href="{to_index}">📐 Зміст: UML і патерни</a><a href="{to_map}">🧭 Карта класів</a>'
            f'<a href="{to_map}#arch">🏗️ Архітектура</a><a href="{md_path.name}">Markdown-версія</a></nav>'
            f'<main>{body}<p class="gen">HTML згенеровано з <code>{md_path.name}</code> скриптом '
            f'<code>classes/build_uml_html.py</code>; діаграми намальовано Mermaid заздалегідь, інтернет не потрібен.</p></main></body></html>\n'), len(blocks)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--mermaid", required=True, help="шлях до mermaid.min.js (v11)")
    js = pathlib.Path(ap.parse_args().mermaid).read_text(encoding="utf-8")
    with sync_playwright() as p:
        browser = p.chromium.launch()
        page = browser.new_page()
        page.set_content("<html><body></body></html>")
        page.add_script_tag(content=js)
        page.evaluate("mermaid.initialize({startOnLoad:false, theme:'default', securityLevel:'strict'})")
        total = 0
        for f in FILES:
            md_path = MODULE / f
            out, n = render(md_path, page)
            md_path.with_suffix(".html").write_text(out, encoding="utf-8")
            total += n
        browser.close()
    print(f"html: {len(FILES)} файлів, діаграм: {total}")


if __name__ == "__main__":
    main()
