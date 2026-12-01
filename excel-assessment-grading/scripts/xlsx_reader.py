"""Read an .xlsx submission without Excel and without re-saving it.

Standard library only (zipfile + xml.etree). Parses what grading needs:
sheets and cells (values, formulas, hidden rows, filters), text boxes,
charts (series references and cached values), chart pictures, pivot tables
and their caches, document properties and Google Sheets markers.

Every function is defensive: a malformed or unusual part returns "nothing
found" rather than raising, so one odd file can't stop the whole check.
"""
import posixpath
import re
import zipfile
import xml.etree.ElementTree as ET

NS = {
    "m": "http://schemas.openxmlformats.org/spreadsheetml/2006/main",
    "r": "http://schemas.openxmlformats.org/officeDocument/2006/relationships",
    "rel": "http://schemas.openxmlformats.org/package/2006/relationships",
    "xdr": "http://schemas.openxmlformats.org/drawingml/2006/spreadsheetDrawing",
    "a": "http://schemas.openxmlformats.org/drawingml/2006/main",
    "c": "http://schemas.openxmlformats.org/drawingml/2006/chart",
    "cp": "http://schemas.openxmlformats.org/package/2006/metadata/core-properties",
    "dc": "http://purl.org/dc/elements/1.1/",
    "ep": "http://schemas.openxmlformats.org/officeDocument/2006/extended-properties",
}
R_ID = "{%s}id" % NS["r"]
R_EMBED = "{%s}embed" % NS["r"]
GOOGLE_MARKERS = (b"__xludf", b"AVERAGE.WEIGHTED", b"_xlfn.SPLIT", b"GOOGLEFINANCE", b"ARRAYFORMULA",
                  b"IMPORTRANGE", b"docs.google.com")


def col_to_num(col):
    n = 0
    for ch in col:
        n = n * 26 + (ord(ch) - 64)
    return n


def num_to_col(n):
    s = ""
    while n:
        n, r = divmod(n - 1, 26)
        s = chr(65 + r) + s
    return s


def split_ref(ref):
    m = re.match(r"\$?([A-Z]+)\$?(\d+)", ref or "")
    return (m.group(1), int(m.group(2))) if m else (None, None)


def parse_range(ref):
    """'A1:C10' -> (c1, r1, c2, r2) as numbers; single cell allowed."""
    ref = (ref or "").replace("$", "")
    parts = ref.split(":")
    c1, r1 = split_ref(parts[0])
    c2, r2 = split_ref(parts[-1])
    if c1 is None or c2 is None:
        return None
    return col_to_num(c1), r1, col_to_num(c2), r2


class Cell:
    __slots__ = ("ref", "row", "col", "value", "formula", "kind")

    def __init__(self, ref, row, col, value, formula, kind):
        self.ref, self.row, self.col, self.value, self.formula, self.kind = ref, row, col, value, formula, kind

    def is_number(self):
        return isinstance(self.value, (int, float)) and not isinstance(self.value, bool)


class Workbook:
    def __init__(self, path):
        self.path = path
        self.zip = zipfile.ZipFile(path)
        self.names = set(self.zip.namelist())
        self._sst = None
        self._cells = {}
        self.sheets = self._read_sheets()          # list of dicts: name, part, state

    # ---------- low level ----------
    def read(self, part):
        try:
            return self.zip.read(part)
        except KeyError:
            return b""

    def xml(self, part):
        data = self.read(part)
        if not data:
            return None
        try:
            return ET.fromstring(data)
        except ET.ParseError:
            return None

    def rels(self, part):
        """Relationships of a part: {rId: absolute target part}."""
        d, f = posixpath.split(part)
        root = self.xml(posixpath.join(d, "_rels", f + ".rels"))
        out = {}
        if root is None:
            return out
        for r in root.findall("rel:Relationship", NS):
            tgt = r.get("Target", "")
            if r.get("TargetMode") == "External":
                out[r.get("Id")] = tgt
                continue
            out[r.get("Id")] = posixpath.normpath(tgt.lstrip("/") if tgt.startswith("/") else posixpath.join(d, tgt))
        return out

    # ---------- workbook ----------
    def _read_sheets(self):
        root = self.xml("xl/workbook.xml")
        rels = self.rels("xl/workbook.xml")
        out = []
        if root is None:
            return out
        for s in root.findall("m:sheets/m:sheet", NS):
            out.append({"name": s.get("name"), "part": rels.get(s.get(R_ID)), "state": s.get("state", "visible")})
        return out

    def sheet(self, name):
        return next((s for s in self.sheets if s["name"] == name), None)

    def shared_strings(self):
        if self._sst is None:
            self._sst = []
            root = self.xml("xl/sharedStrings.xml")
            if root is not None:
                for si in root.findall("m:si", NS):
                    self._sst.append("".join(t.text or "" for t in si.iter("{%s}t" % NS["m"])))
        return self._sst

    def defined_names(self):
        root = self.xml("xl/workbook.xml")
        if root is None:
            return []
        return [(d.get("name"), (d.text or "").strip()) for d in root.findall("m:definedNames/m:definedName", NS)]

    # ---------- cells ----------
    def cells(self, sheet_name):
        """All non-empty cells of a sheet, plus hidden rows and autofilter. Cached."""
        if sheet_name in self._cells:
            return self._cells[sheet_name]
        s = self.sheet(sheet_name)
        res = {"cells": [], "hidden_rows": set(), "autofilter": None, "dimension": None}
        if not s or not s["part"] or s["part"] not in self.names:
            self._cells[sheet_name] = res
            return res
        sst = self.shared_strings()
        mtag = "{%s}" % NS["m"]
        try:
            for _, el in ET.iterparse(self.zip.open(s["part"]), events=("end",)):
                tag = el.tag
                if tag == mtag + "c":
                    ref = el.get("r")
                    col, row = split_ref(ref)
                    t = el.get("t", "n")
                    f = el.find(mtag + "f")
                    v = el.find(mtag + "v")
                    formula = None
                    if f is not None:
                        formula = "=" + (f.text or "") if f.text else ("=[shared]" if f.get("t") == "shared" else "=")
                    val = None
                    if t == "s" and v is not None:
                        try:
                            val = sst[int(v.text)]
                        except (ValueError, IndexError, TypeError):
                            val = None
                    elif t == "inlineStr":
                        is_ = el.find(mtag + "is")
                        val = "".join(x.text or "" for x in is_.iter(mtag + "t")) if is_ is not None else None
                    elif t in ("str", "e"):
                        val = v.text if v is not None else None
                    elif t == "b":
                        val = (v.text == "1") if v is not None else None
                    elif v is not None and v.text is not None:
                        try:
                            x = float(v.text)
                            val = int(x) if x.is_integer() and "." not in v.text and "E" not in v.text.upper() else x
                        except ValueError:
                            val = v.text
                    if val is not None or formula:
                        res["cells"].append(Cell(ref, row, col_to_num(col) if col else 0, val, formula, t))
                    el.clear()
                elif tag == mtag + "row":
                    if el.get("hidden") in ("1", "true"):
                        try:
                            res["hidden_rows"].add(int(el.get("r")))
                        except (TypeError, ValueError):
                            pass
                    el.clear()
                elif tag == mtag + "autoFilter":
                    res["autofilter"] = el.get("ref")
                elif tag == mtag + "dimension":
                    res["dimension"] = el.get("ref")
        except (ET.ParseError, KeyError, zipfile.BadZipFile):
            pass
        self._cells[sheet_name] = res
        return res

    def grid(self, sheet_name):
        """{(row, col): Cell} for a sheet."""
        return {(c.row, c.col): c for c in self.cells(sheet_name)["cells"]}

    # ---------- drawings ----------
    def drawing_parts(self, sheet_name):
        s = self.sheet(sheet_name)
        if not s or not s["part"]:
            return []
        return [t for t in self.rels(s["part"]).values() if "/drawings/drawing" in t]

    def drawing_objects(self, sheet_name):
        """Text boxes, charts and pictures on a sheet, with anchor rows/cols (1-based)."""
        out = []
        for dpart in self.drawing_parts(sheet_name):
            root = self.xml(dpart)
            if root is None:
                continue
            drels = self.rels(dpart)
            for anchor in list(root):
                frm = anchor.find("xdr:from", NS)
                to = anchor.find("xdr:to", NS)
                row = col = row_to = None
                if frm is not None:
                    try:
                        row = int(frm.find("xdr:row", NS).text) + 1
                        col = int(frm.find("xdr:col", NS).text) + 1
                    except (AttributeError, ValueError):
                        pass
                if to is not None:
                    try:
                        row_to = int(to.find("xdr:row", NS).text) + 1
                    except (AttributeError, ValueError):
                        pass
                # charts (possibly inside a group)
                for gf in anchor.iter("{%s}graphicFrame" % NS["xdr"]):
                    ch = gf.find(".//c:chart", NS)
                    if ch is not None and ch.get(R_ID) in drels:
                        out.append({"type": "chart", "row": row, "col": col, "row_to": row_to, "part": drels[ch.get(R_ID)]})
                for pic in anchor.iter("{%s}pic" % NS["xdr"]):
                    blip = pic.find(".//a:blip", NS)
                    media = drels.get(blip.get(R_EMBED)) if blip is not None else None
                    out.append({"type": "picture", "row": row, "col": col, "row_to": row_to, "media": media})
                for sp in anchor.iter("{%s}sp" % NS["xdr"]):
                    paras = []
                    for p in sp.iter("{%s}p" % NS["a"]):
                        t = "".join(x.text or "" for x in p.iter("{%s}t" % NS["a"]))
                        if t.strip():
                            paras.append(t.rstrip())
                    if paras:
                        out.append({"type": "textbox", "row": row, "col": col, "row_to": row_to, "text": "\n".join(paras)})
        return out

    # ---------- charts ----------
    def chart(self, part):
        """Chart types, title and series (name, category/value refs and cached values)."""
        root = self.xml(part)
        info = {"part": part, "types": [], "title": None, "series": []}
        if root is None:
            return info
        plot = root.find(".//c:plotArea", NS)
        if plot is not None:
            info["types"] = [ch.tag.split("}")[1] for ch in plot if ch.tag.endswith("Chart")]
        t = root.find("c:chart/c:title", NS)
        if t is not None:
            info["title"] = " ".join(x.text or "" for x in t.iter("{%s}t" % NS["a"])).strip() or None
        for ser in root.iter("{%s}ser" % NS["c"]):
            s = {"name": None, "name_ref": None, "cat_ref": None, "cat": [], "val_ref": None, "val": []}
            tx = ser.find("c:tx", NS)
            if tx is not None:
                f = tx.find(".//c:f", NS)
                s["name_ref"] = f.text if f is not None else None
                v = tx.find(".//c:v", NS)
                s["name"] = v.text if v is not None else None
            for key, tags in (("cat", ("c:cat", "c:xVal")), ("val", ("c:val", "c:yVal"))):
                for tg in tags:
                    node = ser.find(tg, NS)
                    if node is None:
                        continue
                    f = node.find(".//c:f", NS)
                    s[key + "_ref"] = f.text if f is not None else None
                    pts = {}
                    for pt in node.iter("{%s}pt" % NS["c"]):
                        v = pt.find("c:v", NS)
                        try:
                            idx = int(pt.get("idx"))
                        except (TypeError, ValueError):
                            continue
                        if v is not None and v.text is not None:
                            if key == "val":
                                try:
                                    pts[idx] = float(v.text)
                                except ValueError:
                                    pass
                            else:
                                pts[idx] = v.text
                    s[key] = [pts[i] for i in sorted(pts)]
                    break
            info["series"].append(s)
        return info

    # ---------- Excel tables (ListObjects) ----------
    def tables(self):
        """Excel table name -> {sheet, ref}. Pivots often use a table name as their source."""
        out = {}
        for s in self.sheets:
            if not s["part"]:
                continue
            for t in self.rels(s["part"]).values():
                if "/tables/" in t:
                    root = self.xml(t)
                    if root is not None:
                        for key in (root.get("name"), root.get("displayName")):
                            if key:
                                out[key] = {"sheet": s["name"], "ref": root.get("ref")}
        return out

    # ---------- pivots ----------
    def pivot_caches(self):
        """cacheId -> {source_sheet, source_ref, source_name, has_records, fields}."""
        root = self.xml("xl/workbook.xml")
        rels = self.rels("xl/workbook.xml")
        out = {}
        if root is None:
            return out
        for pc in root.findall("m:pivotCaches/m:pivotCache", NS):
            part = rels.get(pc.get(R_ID))
            d = self.xml(part) if part else None
            info = {"part": part, "source_sheet": None, "source_ref": None, "source_name": None,
                    "has_records": False, "fields": []}
            if d is not None:
                ws = d.find("m:cacheSource/m:worksheetSource", NS)
                if ws is not None:
                    info.update(source_sheet=ws.get("sheet"), source_ref=ws.get("ref"), source_name=ws.get("name"))
                info["fields"] = [f.get("name") for f in d.findall("m:cacheFields/m:cacheField", NS)]
                info["has_records"] = any(t.endswith("pivotCacheRecords") or "pivotCacheRecords" in t
                                          for t in self.rels(part).values())
                info["has_records"] = info["has_records"] and any(
                    p in self.names for p in self.rels(part).values() if "pivotCacheRecords" in p)
            out[pc.get("cacheId")] = info
        return out

    def pivot_tables(self):
        caches = self.pivot_caches()
        out = []
        for s in self.sheets:
            if not s["part"]:
                continue
            for t in self.rels(s["part"]).values():
                if "/pivotTables/" not in t:
                    continue
                root = self.xml(t)
                if root is None:
                    continue
                loc = root.find("m:location", NS)
                cid = root.get("cacheId")
                c = caches.get(cid, {})
                out.append({
                    "sheet": s["name"], "name": root.get("name"),
                    "location": loc.get("ref") if loc is not None else None,
                    "source_sheet": c.get("source_sheet"), "source_ref": c.get("source_ref"),
                    "source_name": c.get("source_name"), "has_records": c.get("has_records", False),
                    "row_fields": [c.get("fields", [None] * 999)[int(f.get("x"))] if f.get("x", "-2").lstrip("-").isdigit()
                                   and int(f.get("x")) >= 0 and int(f.get("x")) < len(c.get("fields", [])) else None
                                   for f in root.findall("m:rowFields/m:field", NS)],
                    "data_fields": [d.get("name") for d in root.findall("m:dataFields/m:dataField", NS)],
                })
        return out

    # ---------- properties and markers ----------
    def properties(self):
        core, app = self.xml("docProps/core.xml"), self.xml("docProps/app.xml")
        g = lambda root, path: (root.find(path, NS).text if root is not None and root.find(path, NS) is not None else None)
        return {
            "creator": g(core, "dc:creator"), "last_modified_by": g(core, "cp:lastModifiedBy"),
            "created": g(core, "{http://purl.org/dc/terms/}created"),
            "modified": g(core, "{http://purl.org/dc/terms/}modified"),
            "application": g(app, "ep:Application"), "app_version": g(app, "ep:AppVersion"),
        }

    def google_markers(self):
        found = set()
        for n in self.names:
            if n.endswith(".xml") and (n.startswith("xl/worksheets/") or n == "xl/workbook.xml"):
                data = self.read(n)
                for mk in GOOGLE_MARKERS:
                    if mk in data:
                        found.add(mk.decode())
        return sorted(found)

    def media(self):
        return sorted(n for n in self.names if n.startswith("xl/media/"))
