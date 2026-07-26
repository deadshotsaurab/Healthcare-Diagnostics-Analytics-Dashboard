import os
import json

base_dir = r"c:\Users\saura\OneDrive\Desktop\New folder (2)"

for filename in ["Metadata", "Settings", "SecurityBindings", "Version", "[Content_Types].xml"]:
    path = os.path.join(base_dir, filename)
    if os.path.exists(path):
        print(f"=== {filename} ({os.path.getsize(path)} bytes) ===")
        with open(path, "rb") as f:
            content = f.read()
        try:
            # Try utf-16
            print(content.decode("utf-16-le", errors="ignore")[:500])
        except Exception:
            print(content[:500])
        print("\n")

# Deep search in DataModel for UTF-16 string literals and M queries
datamodel_path = os.path.join(base_dir, "DataModel")
with open(datamodel_path, "rb") as f:
    raw = f.read()

# UTF-16 search
utf16_text = raw.decode("utf-16-le", errors="ignore")
dax_m_matches = [line.strip() for line in utf16_text.split('\x00') if len(line.strip()) > 3]

print("Total UTF-16 string chunks:", len(dax_m_matches))
print("\nSample string chunks containing keywords like select, table, let, source, dim, fact, revenue:")
keywords = ["let", "source", "table", "dim", "fact", "revenue", "lab", "customer", "phlebotomist", "rating", "refund", "inventory"]
found = [m for m in dax_m_matches if any(k in m.lower() for k in keywords)]
for item in found[:50]:
    if len(item) < 200:
        print("  -", item)
