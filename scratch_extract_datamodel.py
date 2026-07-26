import re
import zipfile
import io
import os

datamodel_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\DataModel"

with open(datamodel_path, "rb") as f:
    data = f.read()

print("DataModel size:", len(data))

# Check if DataModel itself is a zip file or contains embedded zip streams (like VertiPaq .abf / zip)
zip_offsets = []
for i in range(len(data) - 4):
    if data[i:i+4] == b'PK\x03\x04':
        zip_offsets.append(i)

print(f"Found {len(zip_offsets)} ZIP signatures in DataModel")

if zip_offsets:
    for idx, offset in enumerate(zip_offsets[:10]):
        print(f"Attempting to extract zip stream at offset {offset}...")
        try:
            zf = zipfile.ZipFile(io.BytesIO(data[offset:]))
            print(f"  Zip contents: {zf.namelist()}")
            for name in zf.namelist():
                if any(ext in name.lower() for ext in ['.xml', '.json', '.txt', '.csv', '.dat', '.schema']):
                    content = zf.read(name)
                    print(f"    File: {name}, Size: {len(content)}")
        except Exception as e:
            print(f"  Failed: {e}")
else:
    print("No PK zip header at offset 0.")

# Search for ASCII/UTF-8/UTF-16 printable text or CSV-like headers
lines = []
# Find sequence of printable characters
text_ascii = "".join([chr(b) if 32 <= b <= 126 or b in (10, 13, 9) else "\n" for b in data])
clean_lines = [line.strip() for line in text_ascii.split("\n") if len(line.strip()) > 5]

print(f"\nTotal clean text lines extracted: {len(clean_lines)}")
table_header_keywords = ["Customer_ID", "Lab_ID", "Phlebotomist_ID", "Booking_Date", "Transaction_ID", "Reagent_Name", "Complaint_Type"]
matching_lines = [l for l in clean_lines if any(k in l for k in table_header_keywords)]
print(f"Lines containing table headers ({len(matching_lines)}):")
for l in matching_lines[:30]:
    print("  ", l)

