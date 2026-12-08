import sys
from pypdf import PdfReader, PdfWriter
from pypdf.generic import ArrayObject, DictionaryObject, NameObject, NumberObject, FloatObject
src, dst = sys.argv[1], sys.argv[2]
r = PdfReader(src)
w = PdfWriter(clone_from=src)
dests = DictionaryObject()
for name, d in r.named_destinations.items():
    pi = r.get_destination_page_number(d)
    top = float(d.top) + 6 if d.top is not None else float(r.pages[pi].mediabox.top)
    dests[NameObject("/" + name)] = ArrayObject([w.pages[pi].indirect_reference, NameObject("/XYZ"),
                                                 NumberObject(0), FloatObject(round(top, 2)), NumberObject(0)])
root = w._root_object
root[NameObject("/Dests")] = w._add_object(dests)
if "/Names" in root and "/Dests" in root["/Names"]:
    del root["/Names"][NameObject("/Dests")]
n = 0
for page in w.pages:
    for a in page.get("/Annots", []):
        a = a.get_object()
        if a.get("/Subtype") != "/Link" or "/Dest" not in a:
            continue
        d = a["/Dest"]
        name = str(d) if isinstance(d, str) else None
        if name is None:  # explicit array from a previous pass: unsupported here
            continue
        a[NameObject("/Dest")] = NameObject("/" + name)
        x1, y1, x2, y2 = [float(v) for v in a["/Rect"]]
        a[NameObject("/Rect")] = ArrayObject([FloatObject(min(x1, x2)), FloatObject(min(y1, y2)),
                                              FloatObject(max(x1, x2)), FloatObject(max(y1, y2))])
        a[NameObject("/F")] = NumberObject(4)
        a[NameObject("/Border")] = ArrayObject([NumberObject(0)] * 3)
        n += 1
w.write(dst)
print("liens :", n, "· destinations :", len(dests))
