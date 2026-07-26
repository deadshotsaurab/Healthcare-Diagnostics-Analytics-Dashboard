import json
import re
import os

layout_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\Report\Layout"
datamodel_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\DataModel"

with open(layout_path, "r", encoding="utf-16-le") as f:
    layout = json.load(f)

print("=== PAGES & VISUALS DETAILED PARSING ===")
all_measures = set()
all_tables = set()
all_fields = set()

for sec in layout.get("sections", []):
    page_name = sec.get("displayName")
    print(f"\n================ PAGE: {page_name} ================")
    for vc in sec.get("visualContainers", []):
        config_str = vc.get("config")
        filters_str = vc.get("filters")
        query_str = vc.get("query")
        
        cfg = json.loads(config_str) if config_str else {}
        single_visual = cfg.get("singleVisual", {})
        vis_type = single_visual.get("visualType")
        
        # Visual title / header text
        vc_objects = single_visual.get("vcObjects", {})
        title_text = ""
        if "title" in vc_objects:
            title_obj = vc_objects["title"]
            if isinstance(title_obj, list) and len(title_obj) > 0:
                expr = title_obj[0].get("properties", {}).get("text", {}).get("expr", {})
                if "Literal" in expr:
                    title_text = expr["Literal"].get("Value", "")
        
        print(f"\nVisual: [{vis_type}] | Title: {title_text}")
        
        # Extract fields / measures from projections
        projections = single_visual.get("projections", {})
        for proj_key, proj_val in projections.items():
            print(f"  Role: {proj_key}")
            for p in proj_val:
                query_ref = p.get("queryRef")
                print(f"    - QueryRef: {query_ref}")
                if query_ref:
                    all_fields.add(query_ref)
        
        # Extract prototype query structure if available
        prototype_query = single_visual.get("prototypeQuery", {})
        if prototype_query:
            from_clause = prototype_query.get("From", [])
            for f_item in from_clause:
                all_tables.add(f_item.get("Entity"))

print("\n=== EXTRACTED TABLES & FIELDS ===")
print("Tables:", sorted(list(all_tables)))
print("\nAll Fields / Measures referenced in visuals:")
for f in sorted(list(all_fields)):
    print("  ", f)

# Extract readable ASCII/Unicode text blocks or DAX strings from DataModel
print("\n=== DATAMODEL STRING EXTRACTION ===")
with open(datamodel_path, "rb") as f:
    raw = f.read()

# Try finding UTF-16LE strings (min length 4)
text_utf16 = raw.decode("utf-16-le", errors="ignore")
# Find DAX formulas or table/column names in DataModel
dax_patterns = re.findall(r'[A-Za-z0-9_\s]+\[[A-Za-z0-9_\s\%]+\]', text_utf16)
print(f"Sample DAX references found in DataModel: {len(dax_patterns)}")
print("Sample references:", list(set(dax_patterns))[:30])

