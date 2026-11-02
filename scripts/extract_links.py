import re
with open(r'C:\Users\MSI\.gemini\antigravity-cli\brain\3a769a68-d392-4bdb-8e44-13e0b6b9cef6\.system_generated\steps\4186\content.md', 'r', encoding='utf-8') as f:
    text = f.read()

links = re.findall(r'href=["\']([^"\']+\.pdf[^"\']*)["\']', text, re.I)
print('PDF links:', links)

all_links = re.findall(r'href=["\']([^"\']+)["\']', text)
for l in all_links:
    if any(k in l.lower() for k in ['bctc', 'download', 'taichinh', 'pow', '2020']):
        print('Related link:', l)
