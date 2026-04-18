import json
import re

html_url = input("Enter the Digialm Response Sheet URL: ").strip()
json_path = 'c:/Users/ASUS/Desktop/HCI TEST/answer_key.json'

import urllib.request
req = urllib.request.Request(html_url, headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})

print("Fetching URL...")
with urllib.request.urlopen(req) as response:
    html = response.read().decode('utf-8')
print("Successfully fetched HTML content. Calculating score...")

with open(json_path, 'r') as f:
    data = json.load(f)

# Initialize
for qid in data:
    data[qid]["status"] = "Not Answered"
    data[qid]["chosen_option"] = None
    data[qid]["earned_marks"] = 0.0

# Split by the question container.
# In digialm html, usually each question is within `<div class="question-pnl"`
blocks = html.split('<div class="question-pnl"')

for block in blocks[1:]:
    # Find the ID
    id_match = re.search(r'Question ID\s*(?::|</td>)\s*(?:<td[^>]*>)?\s*(2284829\d{3})\s*(?:</td>|<)', block, re.IGNORECASE)
    if not id_match:
        # Some platforms have slight variations, try a more relaxed search
        id_match = re.search(r'(2284829\d{3})', block)
    
    if not id_match:
        continue
    
    qid = id_match.group(1)
    if qid not in data:
        continue
        
    q_data = data[qid]
    
    # Status
    status_match = re.search(r'Status\s*:\s*</td>\s*<td[^>]*>([^<]+)</td>', block, re.IGNORECASE)
    status = "Not Answered"
    if status_match:
        status = status_match.group(1).strip()
        q_data["status"] = status
    
    if "Answered" in status:
        if q_data["question_type"] in ["MCQ", "MSQ"]:
            # Jumbling Map extraction
            jumbleMap = {}
            for opt in ["A", "B", "C", "D"]:
                pattern = re.compile(opt + r"\.\s*<img[^>]+name=\"[^\"]+_([a-d])\.png\"", re.IGNORECASE)
                match = pattern.search(block)
                if not match:
                    pattern = re.compile(opt + r"\.\s*<img[^>]+src=\"[^\"]+(?:[a-z0-9_]+|[A-Za-z]+)([a-d])\.png\"", re.IGNORECASE)
                    match = pattern.search(block)
                if match:
                    jumbleMap[opt] = match.group(1).upper()
                else:
                    jumbleMap[opt] = opt
                    
            ans_match = re.search(r'Chosen Option\s*:\s*(?:</td>)?\s*<td[^>]*>([^<]+)</td>', block, re.IGNORECASE)
            if ans_match:
                chosen = ans_match.group(1).strip()
                q_data["chosen_option"] = chosen
                
                # Check correctness
                masterChosenArray = []
                for ans in chosen.upper().split(','):
                    ans_norm = ans.strip()
                    masterChosenArray.append(jumbleMap.get(ans_norm, ans_norm))
                
                actualMasterChosenStr = ",".join(masterChosenArray)
                q_data["actual_master_chosen"] = actualMasterChosenStr
                
                key = str(q_data["answer_key"]).upper()
                
                if q_data["question_type"] == "MCQ":
                    is_correct = (actualMasterChosenStr == key)
                elif q_data["question_type"] == "MSQ":
                    chosen_set = set(masterChosenArray)
                    key_set = set(x.strip() for x in key.split(';'))
                    is_correct = (chosen_set == key_set)
                
                if is_correct:
                    q_data["earned_marks"] = float(q_data["marks"])
                else:
                    if q_data["question_type"] == "MCQ":
                        if q_data["marks"] == 1:
                            q_data["earned_marks"] = -1/3
                        elif q_data["marks"] == 2:
                            q_data["earned_marks"] = -2/3
                    else:
                        q_data["earned_marks"] = 0.0
                        
        elif q_data["question_type"] == "NAT":
            ans_match = re.search(r'Given Answer\s*:\s*</td>\s*<td[^>]*>([\-\d\.]+|--)</td>', block, re.IGNORECASE)
            if ans_match and ans_match.group(1).strip() != '--':
                chosen = ans_match.group(1).strip()
                q_data["chosen_option"] = chosen
                
                # Parse key range "A to B"
                key = str(q_data["answer_key"])
                try:
                    chosen_val = float(chosen)
                    key_parts = key.split('to')
                    min_val = float(key_parts[0].strip())
                    max_val = float(key_parts[1].strip())
                    
                    if min_val <= chosen_val <= max_val:
                        q_data["earned_marks"] = float(q_data["marks"])
                    else:
                        q_data["earned_marks"] = 0.0
                except Exception as e:
                    pass

total_score = sum(item.get("earned_marks", 0.0) for item in data.values())

with open('c:/Users/ASUS/Desktop/HCI TEST/answer_key_with_responses.json', 'w') as f:
    json.dump(data, f, indent=4)

print(f"Total calculated score: {total_score}")
print(f"Total Attempted: {sum(1 for x in data.values() if 'Answered' in x['status'])}")
