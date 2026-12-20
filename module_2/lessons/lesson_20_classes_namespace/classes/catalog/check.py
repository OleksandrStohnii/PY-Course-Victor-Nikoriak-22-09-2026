"""Перевірка каталогу методів: python3 catalog/check.py catalog/<файл>.py [--show]

Формат файлу:  CATALOG = {"<власник>": {"<метод>": (вид, опис, код)}}
  власник — як у required.json["public"] (str, dict, collections.Counter, decimal.Decimal …)
  вид     — mut (змінює об'єкт) | new (повертає новий) | info (лише читає) | create (створює) | none (приклад показує помилку/пастку)
  опис    — 1–2 речення українською, простими словами (HTML-теги <code>…</code> дозволені)
  код     — самодостатній приклад (свої імпорти всередині); останній рядок-вираз друкується, як у консолі
Для дандерів: DUNDERS = {"__add__": ("опис", "як викликається, напр. a + b")}
"""
import importlib.util, json, pathlib, re, sys
HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from build_pages import run_example  # noqa: E402

path = pathlib.Path(sys.argv[1]); show = "--show" in sys.argv
spec = importlib.util.spec_from_file_location("cat", path); mod = importlib.util.module_from_spec(spec); spec.loader.exec_module(mod)
req = json.loads((HERE / "required.json").read_text(encoding="utf-8"))
problems = 0
if hasattr(mod, "CATALOG"):
    for owner, methods in mod.CATALOG.items():
        need = set(req["public"].get(owner, []))
        if not need: print(f"!! невідомий власник {owner}"); problems += 1
        miss = need - set(methods); extra = set(methods) - need
        if miss: print(f"!! {owner}: бракує {sorted(miss)}"); problems += 1
        if extra: print(f"!! {owner}: зайві {sorted(extra)}"); problems += 1
        for name, entry in methods.items():
            if len(entry) != 3 or entry[0] not in ("mut", "new", "info", "create", "none"):
                print(f"!! {owner}.{name}: формат (вид, опис, код)"); problems += 1; continue
            kind, text, code = entry
            if not re.search(r"[а-яіїєґ]", text, re.I): print(f"!! {owner}.{name}: опис не українською"); problems += 1
            out = run_example("", code)
            raised = bool(re.match(r"^[A-Z]\w*(Error|Exception|Warning|Exit|Iteration|Interrupt)\b", out.split("\n")[-1]))
            if raised and kind != "none": print(f"!! {owner}.{name}: несподіваний виняток → {out.splitlines()[-1]}"); problems += 1
            if kind == "none" and not raised: print(f"?  {owner}.{name}: вид none, але винятку немає (ок, якщо це пастка без помилки)")
            if show: print(f"--- {owner}.{name} [{kind}]\n{code}\n=> {out}")
if hasattr(mod, "DUNDERS"):
    need = set(req["dunders"]); miss = need - set(mod.DUNDERS)
    if miss: print(f"!! бракує дандерів: {sorted(miss)}"); problems += 1
    for n, e in mod.DUNDERS.items():
        if len(e) != 2 or not re.search(r"[а-яіїєґ]", e[0], re.I): print(f"!! {n}: формат (опис укр., як викликається)"); problems += 1
print("OK" if not problems else f"проблем: {problems}")
