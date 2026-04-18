import re

with open('c:/Users/ASUS/Desktop/HCI TEST/new_response_sheet.html', 'r', encoding='utf-8') as f:
    content = f.read()

# Let's find patterns like Question ID and Status
matches = re.findall(r'Question ID\s*:\s*</td>\s*<td.*?>(2284829\d{3})</td>', content)
print(f"Total Questions Found: {len(matches)}")

# Let's print the neighborhood of the first match to understand the structure
idx = content.find(matches[0]) if matches else -1
if (idx != -1):
    print(content[idx-500:idx+1500])

