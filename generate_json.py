import json
import re

file_path = 'c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html'
with open(file_path, 'r') as f:
    lines = [line.strip() for line in f if line.strip()]

data = {}
i = 0
while i < len(lines):
    # Try to find a number as Q. No.
    if lines[i].isdigit() and 1 <= int(lines[i]) <= 65:
        q_no = int(lines[i])
        session = lines[i+1]
        
        # In case there are some lines mixed up, let's ensure we get the right types.
        q_type = lines[i+2]
        section = lines[i+3]
        answer_key = lines[i+4]
        marks = int(lines[i+5])
        
        question_id = str(2284829149 + q_no)
        
        data[question_id] = {
            "question_number": q_no,
            "question_type": q_type,
            "section": section,
            "answer_key": answer_key,
            "marks": marks
        }
        
        i += 6
    else:
        i += 1

with open('c:/Users/ASUS/Desktop/HCI TEST/answer_key.json', 'w') as f:
    json.dump(data, f, indent=4)

print(f"Generated JSON for {len(data)} questions.")
