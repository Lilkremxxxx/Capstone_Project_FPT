import re
import fitz

with open('BCTC_Theo_Ma/PC_Tuan/POW/POW_raw/POW_Q3_2020.pdf', 'rb') as f:
    data = f.read()

# Find all obj definitions
objs = {}
for m in re.finditer(rb'(\d+)\s+(\d+)\s+obj', data):
    obj_id = int(m.group(1))
    gen_id = int(m.group(2))
    offset = m.start()
    objs[obj_id] = (offset, gen_id)

print(f'Total objects found: {len(objs)}')

# Find all /Type /Page objects
page_objs = []
for obj_id, (offset, gen) in objs.items():
    # Slice a reasonable chunk to inspect dict
    chunk = data[offset:offset+1000]
    if b'/Type' in chunk and b'/Page' in chunk and b'/Pages' not in chunk:
        # Check that /Type /Page is present as token
        if re.search(rb'/Type\s*/Page\b', chunk):
            page_objs.append(obj_id)

print(f'Total Page objects found: {len(page_objs)}')
page_objs.sort()
print('Page object IDs:', page_objs[:10], '...')
