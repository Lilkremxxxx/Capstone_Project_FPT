import re
import fitz

with open('BCTC_Theo_Ma/PC_Tuan/POW/POW_raw/POW_Q3_2020.pdf', 'rb') as f:
    data = f.read()

# Find all page objects in order
# Page 1 is 355
pages = [355]
# Rest are 1, 7, 13, 19, ...
for m in re.finditer(rb'(\d+)\s+0\s+obj\s*<<([^>]+)>>', data):
    obj_id = int(m.group(1))
    body = m.group(2)
    if b'/Page' in body and b'/Parent 351 0 R' in body and obj_id != 355:
        if obj_id not in pages:
            pages.append(obj_id)

print(f"Total reconstructed pages: {len(pages)}")
print(f"Page order: {pages}")

# Create object 351 (Pages)
kids_str = " ".join(f"{p} 0 R" for p in pages)
obj_351 = f"""
351 0 obj
<< /Type /Pages /Kids [{kids_str}] /Count {len(pages)} >>
endobj
""".encode('ascii')

# Create object 352 (Catalog)
obj_352 = b"""
352 0 obj
<< /Type /Catalog /Pages 351 0 R >>
endobj
"""

# Append to data
repaired = data + obj_351 + obj_352

objs = {}
for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj', data):
    obj_id = int(m.group(1))
    gen_id = int(m.group(2))
    offset = m.start()
    objs[obj_id] = (offset, gen_id)

offset_351 = len(data)
offset_352 = offset_351 + len(obj_351)

all_objs = dict(objs)
all_objs[351] = (offset_351, 0)
all_objs[352] = (offset_352, 0)

max_id = max(all_objs.keys())
xref_lines = [f"xref\n0 {max_id + 1}\n0000000000 65535 f \n"]
for i in range(1, max_id + 1):
    if i in all_objs:
        off = all_objs[i][0]
        xref_lines.append(f"{off:010d} 00000 n \n")
    else:
        xref_lines.append("0000000000 00000 f \n")

xref_content = "".join(xref_lines).encode('ascii')
xref_offset = len(data) + len(obj_351) + len(obj_352)

trailer = f"""trailer
<< /Size {max_id + 1} /Root 352 0 R >>
startxref
{xref_offset}
%%EOF
""".encode('ascii')

repaired = data + obj_351 + obj_352 + xref_content + trailer

try:
    doc = fitz.open(stream=repaired, filetype='pdf')
    print(f"SUCCESS! Repaired doc page count: {len(doc)}")
    for i in range(min(5, len(doc))):
        page = doc[i]
        pix = page.get_pixmap(dpi=72)
        print(f"Page {i+1}: {pix.width}x{pix.height}, text len: {len(page.get_text())}")
    
    doc.save('BCTC_Theo_Ma/PC_Tuan/POW/POW_raw/POW_Q3_2020_repaired.pdf')
    print("Saved repaired PDF to POW_Q3_2020_repaired.pdf")
except Exception as e:
    print(f"Error opening repaired PDF: {e}")
