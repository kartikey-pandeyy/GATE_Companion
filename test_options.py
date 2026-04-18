import re
html = open('c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html', 'r', encoding='utf-8').read()
blocks = re.split(r'<div class="question-pnl"', html)
if len(blocks) > 2:
    print(blocks[2][1500:3000])
