import re

html_path = 'c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html'

with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

blocks = re.split(r'Question ID :|Question\s*ID\s*</td>', html)

# print the first 2000 chars of the second block (which should contain the first question)
if len(blocks) > 1:
    print(blocks[1][:2000])

