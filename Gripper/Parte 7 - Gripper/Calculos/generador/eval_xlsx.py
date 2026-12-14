"""Evalúa las fórmulas de la planilla (subconjunto de Excel que usa) y guarda los valores en JSON."""
import sys, json, re, math
sys.path.insert(0, sys.argv[1])
import openpyxl

src, out = sys.argv[2], sys.argv[3]
wb = openpyxl.load_workbook(src)
names = {}
for n, dn in wb.defined_names.items():
    sh, ref = dn.attr_text.lstrip("=").split("!")
    names[n] = (sh.strip("'"), ref.replace("$", ""))

memo = {}

def cell(sheet, ref):
    key = f"{sheet}!{ref}"
    if key in memo:
        return memo[key]
    v = wb[sheet][ref].value
    if isinstance(v, str) and v.startswith("="):
        v = evaluate(sheet, v[1:])
    memo[key] = v
    return v

def rng(sheet, a, b):
    ws = wb[sheet]
    return [cell(sheet, c.coordinate) for row in ws[a:b] for c in row]

def split_top(s, sep):
    parts, depth, q, cur = [], 0, False, ""
    for ch in s:
        if ch == '"': q = not q
        if not q:
            if ch == "(": depth += 1
            elif ch == ")": depth -= 1
            elif ch == sep and depth == 0:
                parts.append(cur); cur = ""; continue
        cur += ch
    parts.append(cur)
    return parts

def fmt_text(v, f):
    dec = len(f.split(".")[1]) if "." in f else 0
    return f"{v:.{dec}f}".replace(".", ",")

def cat(*a):
    return "".join(x if isinstance(x, str) else (str(int(x)) if float(x).is_integer() else str(x)) for x in a)

def evaluate(sheet, f):
    f = f.strip()
    if len(split_top(f, "&")) > 1:
        return cat(*[evaluate(sheet, p) for p in split_top(f, "&")])
    # INDEX(rango, MATCH(x, rango, 0))
    m = re.fullmatch(r"INDEX\((\w+)!\$?(\w+?)\$?(\d+):\$?(\w+?)\$?(\d+),MATCH\((\w+),(\w+)!\$?(\w+?)\$?(\d+):\$?(\w+?)\$?(\d+),0\)\)", f)
    if m:
        sh = m.group(1)
        vals = rng(sh, m.group(2) + m.group(3), m.group(4) + m.group(5))
        hdr = rng(m.group(7), m.group(8) + m.group(9), m.group(10) + m.group(11))
        key = evaluate(sheet, m.group(6))
        return vals[hdr.index(key)]
    env = {
        "PI": lambda: math.pi, "SQRT": math.sqrt, "RADIANS": math.radians, "DEGREES": math.degrees,
        "TAN": math.tan, "SIN": math.sin, "ATAN": math.atan, "LN": math.log,
        "IF": lambda c, a, b=False: a if c else b, "MIN": min, "MAX": max,
        "CEILING": lambda x, s: math.ceil(round(x / s, 9)) * s, "TEXT": fmt_text,
    }
    py = f.replace("^", "**").replace("<>", "!=")
    py = re.sub(r"(?<![<>!=])=(?!=)", "==", py)
    def rep(mo):
        tok = mo.group(0)
        if tok in env:
            return tok
        if tok in names:
            sh, ref = names[tok]
            env["_" + tok] = cell(sh, ref)
            return "_" + tok
        if re.fullmatch(r"[A-Z]{1,3}\d+", tok):
            env["_" + tok] = cell(sheet, tok)
            return "_" + tok
        if re.fullmatch(r"\d+(\.\d+)?(E-?\d+)?", tok):
            return tok
        raise NameError(tok)
    # tokens fuera de comillas
    parts = re.split(r'("[^"]*")', py)
    for i in range(0, len(parts), 2):
        parts[i] = re.sub(r"[A-Za-z_][A-Za-z_0-9]*|\d+(?:\.\d+)?(?:E-?\d+)?", rep, parts[i])
    return eval("".join(parts), {"__builtins__": {}}, env)

vals, errs = {}, []
for ws in wb.worksheets:
    for row in ws.iter_rows():
        for c in row:
            if isinstance(c.value, str) and c.value.startswith("="):
                ref = f"{ws.title}!{c.coordinate}"
                try:
                    vals[ref] = cell(ws.title, c.coordinate)
                except Exception as e:
                    errs.append((ref, c.value, repr(e)))
json.dump(vals, open(out, "w", encoding="utf8"), ensure_ascii=False, indent=0)
print("evaluadas", len(vals), "errores", len(errs))
for e in errs:
    print(e)
