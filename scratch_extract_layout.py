import json
import os

layout_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\Report\Layout"

with open(layout_path, "r", encoding="utf-16-le") as f:
    layout = json.load(f)

print(f"Total Sections (Pages): {len(layout.get('sections', []))}\n")

full_report_structure = []

for s_idx, sec in enumerate(layout.get('sections', [])):
    page_info = {
        "page_index": s_idx + 1,
        "name": sec.get("name"),
        "displayName": sec.get("displayName"),
        "visuals": []
    }
    
    for v_idx, vc in enumerate(sec.get("visualContainers", [])):
        config_raw = vc.get("config")
        filters_raw = vc.get("filters")
        query_raw = vc.get("query")
        
        cfg = json.loads(config_raw) if config_raw else {}
        single_visual = cfg.get("singleVisual", {})
        vis_type = single_visual.get("visualType")
        
        # Get visual title text
        vc_objects = single_visual.get("vcObjects", {})
        title_text = ""
        if "title" in vc_objects:
            title_list = vc_objects["title"]
            if isinstance(title_list, list) and len(title_list) > 0:
                expr = title_list[0].get("properties", {}).get("text", {}).get("expr", {})
                if "Literal" in expr:
                    title_text = expr["Literal"].get("Value", "")
        
        # Collect projections
        projections = single_visual.get("projections", {})
        fields_by_role = {}
        for role, proj_items in projections.items():
            fields_by_role[role] = [p.get("queryRef") for p in proj_items if p.get("queryRef")]
            
        vis_info = {
            "vis_index": v_idx + 1,
            "type": vis_type,
            "title": title_text,
            "projections": fields_by_role,
            "x": vc.get("x"),
            "y": vc.get("y"),
            "width": vc.get("width"),
            "height": vc.get("height")
        }
        page_info["visuals"].append(vis_info)
        
    full_report_structure.append(page_info)

with open(r"c:\Users\saura\OneDrive\Desktop\New folder (2)\scratch_full_layout.json", "w", encoding="utf-8") as f_out:
    json.dump(full_report_structure, f_out, indent=2)

print("Saved full report structure to scratch_full_layout.json!")

# Print executive summary of pages and visuals
for page in full_report_structure:
    print(f"=== Page {page['page_index']}: {page['displayName']} ({len(page['visuals'])} visuals) ===")
    for v in page['visuals']:
        title_str = f"'{v['title']}'" if v['title'] else "(No Title)"
        roles_summary = ", ".join([f"{r}: {vals}" for r, vals in v['projections'].items()])
        print(f"  [{v['type']}] {title_str} -> {roles_summary}")
    print()
