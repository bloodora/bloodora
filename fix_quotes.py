# fix_quotes.py নামে একটি ফাইল তৈরি করুন:

import re

with open('app.py', 'r', encoding='utf-8') as f:
    content = f.read()

# Fix mismatched quotes in flash() calls
content = re.sub(r"flash\(([^,]+),\s*'([^']+)\"\)", r"flash(\1, '\2')", content)
content = re.sub(r'flash\(([^,]+),\s*"([^"]+)\'\) ', r'flash(\1, "\2")', content)

with open('app.py', 'w', encoding='utf-8') as f:
    f.write(content)

print("✅ Quotes fixed!")