"""Check all in-text citations vs reference list and DOIs/URLs in
Kemp, Xu, & Cropper (2026) Version of Record JATS XML (PMC13733552).
"""
import xml.etree.ElementTree as ET
import re

tree = ET.parse("/tmp/audit_phantomlighthouse/ncbi_PMC13733552.xml")
root = tree.getroot()

refs = {}
for ref in root.findall(".//ref-list/ref"):
    rid = ref.attrib.get("id")
    txt = re.sub(r"\s+", " ", "".join(ref.itertext())).strip()
    yr = ref.find(".//year")
    refs[rid] = (yr.text if yr is not None else "?", txt)

xrefs = []
for xr in root.iter("xref"):
    if xr.attrib.get("ref-type") == "bibr":
        xrefs.append((xr.attrib.get("rid"), "".join(xr.itertext())))

cited_ids = set(r for r, _ in xrefs)
ref_ids = set(refs.keys())

print(f"Total refs: {len(ref_ids)}, Total in-text bibr xrefs: {len(xrefs)}, Unique cited: {len(cited_ids)}")
print("Uncited refs:", sorted(ref_ids - cited_ids))
print("Broken xrefs (missing from ref-list):", sorted(cited_ids - ref_ids))

# Check year match between in-text xref text and ref year
mismatches = []
for rid, txt in xrefs:
    if rid in refs:
        ryr = refs[rid][0]
        if ryr not in txt:
            mismatches.append((rid, txt, ryr, refs[rid][1][:80]))
print("In-text vs ref-list year mismatches:", mismatches)

# Check fig/table xrefs
fig_ids = {el.attrib.get("id") for el in root.iter("fig")}
tab_ids = {el.attrib.get("id") for el in root.iter("table-wrap")}
for xr in root.iter("xref"):
    rt = xr.attrib.get("ref-type")
    rid = xr.attrib.get("rid")
    if rt == "fig" and rid not in fig_ids:
        print("Broken fig xref:", rid, "".join(xr.itertext()))
    if rt == "table" and rid not in tab_ids:
        print("Broken table xref:", rid, "".join(xr.itertext()))
print("Fig IDs:", sorted(fig_ids), "Table IDs:", sorted(tab_ids))
