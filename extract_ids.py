import re
import pprint

content = open('c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html', 'r').read()

blocks = re.split(r'Q\.(\d+)', content)
result = {}
for i in range(1, len(blocks)-1, 2):
    q_num = blocks[i]
    q_content = blocks[i+1]
    
    id_match = re.search(r'Question ID :\s*(\d+)', q_content)
    if id_match:
        result[q_num] = id_match.group(1)

pprint.pprint(result)
