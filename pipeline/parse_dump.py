import bz2, json, re, sys, os, importlib.util
import xml.etree.ElementTree as ET
spec = importlib.util.spec_from_file_location("fd", os.path.join(os.path.dirname(os.path.abspath(__file__)), "fetch_defs.py"))
fd = importlib.util.module_from_spec(spec); spec.loader.exec_module(fd)
src, out = sys.argv[1], sys.argv[2]
n = k = 0
with bz2.open(src, "rb") as f, open(out, "w") as o:
    for ev, el in ET.iterparse(f, events=("end",)):
        if not el.tag.endswith("}page") and el.tag != "page":
            continue
        ns = el.find("{*}ns"); title = el.find("{*}title"); txt = el.find("{*}revision/{*}text")
        if ns is not None and ns.text == "0" and title is not None and txt is not None and txt.text:
            t = title.text
            if re.fullmatch(r"[a-z]{3,11}", t):
                n += 1
                r = fd.parse(t, txt.text)
                if r and (r["d"] or len(r["s"]) >= 2):
                    o.write(json.dumps(r, ensure_ascii=False) + "\n"); k += 1
        el.clear()
print("voci", n, "con definizione", k)
