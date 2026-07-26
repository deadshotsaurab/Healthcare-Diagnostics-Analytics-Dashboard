import re

datamodel_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\DataModel"

with open(datamodel_path, "rb") as f:
    raw = f.read()

ascii_strings = re.findall(b'[\x20-\x7E]{4,}', raw)
print(f"Total ASCII strings (len>=4): {len(ascii_strings)}")
for s in ascii_strings[:50]:
    print("  ", s)
