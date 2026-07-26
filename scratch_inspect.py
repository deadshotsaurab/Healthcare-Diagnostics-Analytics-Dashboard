import json
import os

layout_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\Report\Layout"
datamodel_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\DataModel"

print("--- LAYOUT ANALYSIS ---")
if os.path.exists(layout_path):
    with open(layout_path, "r", encoding="utf-16-le") as f:
        layout = json.load(f)
    print("Layout keys:", list(layout.keys()))
    sections = layout.get("sections", [])
    print(f"Total Pages: {len(sections)}")
    for i, sec in enumerate(sections):
        print(f"\n--- Page {i+1}: {sec.get('displayName')} (Name: {sec.get('name')}) ---")
        visual_containers = sec.get("visualContainers", [])
        print(f"Visual containers count: {len(visual_containers)}")
        for vc in visual_containers:
            config_str = vc.get("config")
            if config_str:
                try:
                    cfg = json.loads(config_str)
                    single_visual = cfg.get("singleVisual", {})
                    vis_type = single_visual.get("visualType")
                    print(f"  Visual type: {vis_type}")
                except Exception as e:
                    pass

print("\n--- DATAMODEL ANALYSIS ---")
if os.path.exists(datamodel_path):
    size = os.path.getsize(datamodel_path)
    print(f"DataModel file size: {size} bytes")
    with open(datamodel_path, "rb") as f:
        header = f.read(100)
    print("Header bytes (first 100):", header[:50])
