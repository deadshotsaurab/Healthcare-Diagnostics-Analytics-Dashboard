import struct

datamodel_path = r"c:\Users\saura\OneDrive\Desktop\New folder (2)\DataModel"

with open(datamodel_path, "rb") as f:
    data = f.read()

print("Data size:", len(data))

# An SSAS ABF backup file contains header records.
# Let's inspect text occurrences across the file by scanning 2-byte UTF-16 strings or 1-byte strings.
words = []
current = []
for byte in data:
    if 32 <= byte <= 126:
        current.append(chr(byte))
    else:
        if len(current) >= 4:
            words.append("".join(current))
        current = []

print(f"Total ASCII tokens >= 4 chars: {len(words)}")
# Find tokens with capital letters or letters only
readable_words = [w for w in words if w.isalpha() and len(w) >= 3]
print("Sample readable words:", readable_words[:50])

# Let's check UTF-16-LE tokens
words_u16 = []
curr_u16 = []
for i in range(0, len(data)-1, 2):
    char_code = data[i] + (data[i+1] << 8)
    if 32 <= char_code <= 126:
        curr_u16.append(chr(char_code))
    else:
        if len(curr_u16) >= 4:
            words_u16.append("".join(curr_u16))
        curr_u16 = []

print(f"Total UTF-16 tokens >= 4 chars: {len(words_u16)}")
readable_u16 = [w for w in words_u16 if any(c.isalpha() for c in w) and len(w) >= 3]
print("Sample UTF-16 words:", readable_u16[:50])

