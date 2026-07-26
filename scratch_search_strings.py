import re

datamodel_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\DataModel"

with open(datamodel_path, "rb") as f:
    raw = f.read()

print("DataModel total size:", len(raw))

# Find printable ASCII strings of length >= 3
ascii_strings = re.findall(b'[\x20-\x7E]{3,}', raw)
print(f"Total ASCII strings found: {len(ascii_strings)}")

# Filter interesting strings
keywords = [b"Dim_", b"Fact_", b"Table", b"Column", b"Measure", b"Revenue", b"Customer", b"Lab", b"Phlebotomist", b"Inventory", b"Feedback", b"Date", b"Rating", b"Refund", b"Cost", b"Profit", b"Test"]
found_ascii = [s.decode('ascii', errors='ignore') for s in ascii_strings if any(k in s for k in keywords)]

print(f"\nUnique matching ASCII strings ({len(set(found_ascii))}):")
for s in sorted(list(set(found_ascii)))[:100]:
    print("  ", s)

# Find printable UTF-16LE strings of length >= 3
utf16_strings = []
# Pattern for UTF-16LE: sequence of pairs (char, \x00) where char is printable ASCII
pattern = re.compile(b'(?:[\x20-\x7E]\x00){3,}')
for match in pattern.finditer(raw):
    try:
        decoded = match.group(0).decode('utf-16-le')
        utf16_strings.append(decoded)
    except Exception:
        pass

print(f"\nTotal UTF-16LE strings found: {len(utf16_strings)}")
found_utf16 = [s for s in utf16_strings if any(k.decode().lower() in s.lower() for k in keywords)]
print(f"Unique matching UTF-16 strings ({len(set(found_utf16))}):")
for s in sorted(list(set(found_utf16)))[:100]:
    print("  ", s)

