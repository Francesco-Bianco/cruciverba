import bz2, json, re, sys
from collections import Counter
import xml.etree.ElementTree as ET
src, out = sys.argv[1], sys.argv[2]
cnt = Counter(); link = re.compile(r"\[\[([a-zàèéìòù]+)(?:\||\]\])")
with bz2.open(src, "rb") as f:
    for ev, el in ET.iterparse(f, events=("end",)):
        if el.tag.endswith("page"):
            ns = el.find("{*}ns"); txt = el.find("{*}revision/{*}text")
            if ns is not None and ns.text == "0" and txt is not None and txt.text:
                for m in link.findall(txt.text): cnt[m] += 1
            el.clear()
json.dump(cnt, open(out, "w"))
print("parole citate", len(cnt), "top", cnt.most_common(8))
