import re

content = open('c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html', 'r').read()

blocks = re.split(r'Q\.(\d+)', content)
for i in range(1, len(blocks)-1, 2):
    q_num = blocks[i]
    q_content = blocks[i+1]
    
    if q_num == '9':
        print(q_content[:500])
