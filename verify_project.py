import os
import json
import urllib.request

base_dir = r"c:\Users\saura\OneDrive\Desktop\New folder (2)"

files_to_check = ["index.html", "styles.css", "app.js", "app.py", "data/data.json"]
for f in files_to_check:
    path = os.path.join(base_dir, f)
    if os.path.exists(path):
        size = os.path.getsize(path)
        print(f"[OK] File '{f}' exists ({size} bytes)")
    else:
        print(f"[MISSING] File '{f}' MISSING!")

# Verify data.json schema & counts
data_path = os.path.join(base_dir, "data", "data.json")
with open(data_path, "r", encoding="utf-8") as f:
    data = json.load(f)

print("\n--- DATASET VERIFICATION ---")
print("Tables in data.json:", list(data.keys()))
for tbl, rows in data.items():
    print(f"  Table '{tbl}': {len(rows)} rows")

print("\n[OK] Project verification complete!")
