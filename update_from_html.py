import json
import re

html_path = 'c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html'
json_path = 'c:/Users/ASUS/Desktop/HCI TEST/answer_key.json'

with open(html_path, 'r', encoding='utf-8') as f:
    html = f.read()

with open(json_path, 'r') as f:
    data = json.load(f)

# Initialize
for qid in data:
    data[qid]["status"] = "Not Answered"
    data[qid]["chosen_option"] = None
    data[qid]["earned_marks"] = 0.0

# In digialm html, each question is usually contained in a table or div.
# We can look for tables that have the "menu-tbl" class which contains the status and chosen options.
# Usually:
# <td class="bold">Question ID :</td>\s*<td>2284829158</td>
# <td class="bold">Status :</td>\s*<td>Not Answered</td>
# <td class="bold">Chosen Option :</td>\s*<td>D</td>
# For NAT:
# <td class="bold">Given Answer :</td>\s*<td>5</td>

# Let's extract Question ID and its associated attributes by finding all occurrences
# of 'Question ID :' and then getting the immediate following attributes before the next Question ID.

blocks = re.split(r'Question ID :|Question\s*ID\s*</td>', html)

for block in blocks[1:]:
    # The ID should be the first number
    id_match = re.search(r'(?:<td[^>]*>)?\s*(2284829\d{3})\s*(?:</td>)?', block)
    if not id_match:
        continue
    
    qid = id_match.group(1)
    if qid not in data:
        continue
        
    q_data = data[qid]
    
    # Status
    # Might be "Status : </td> <td> Answered </td>"
    status_match = re.search(r'Status\s*(?::|</td>)\s*(?:<td[^>]*>)?\s*([\w\s]+?)\s*(?:</td>|<)', block, re.IGNORECASE)
    status = "Not Answered"
    if status_match:
        status_text = status_match.group(1).strip()
        # Status text could be "Not Attempted and Marked For Review", "Answered", etc.
        status = status_text
        q_data["status"] = status
    
    if "Answered" in status:
        if q_data["question_type"] in ["MCQ", "MSQ"]:
            # Chosen Option
            ans_match = re.search(r'Chosen Option\s*(?::|</td>)\s*(?:<td[^>]*>)?\s*([A-D](?:\s*,\s*[A-D])*)\s*(?:</td>|<)', block, re.IGNORECASE)
            if ans_match:
                chosen = ans_match.group(1).strip()
                q_data["chosen_option"] = chosen
                
                # Check correctness
                key = q_data["answer_key"]
                if q_data["question_type"] == "MCQ":
                    is_correct = (chosen.upper() == key.upper())
                elif q_data["question_type"] == "MSQ":
                    chosen_set = set(x.strip().upper() for x in chosen.split(','))
                    key_set = set(x.strip().upper() for x in key.split(';'))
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
            # For NAT: Given 128
            ans_match = re.search(r'Given\s*(?:Answer\s*(?::|</td>)?)\s*(?:<td[^>]*>)?\s*([\-\d\.]+)\s*(?:</td>|<)', block, re.IGNORECASE)
            # Some digialm html versions don't have "Answer:" just "Given "
            if not ans_match:
                 ans_match = re.search(r'Given\s*<[bstr]+>\s*([\-\d\.]+)\s*<', block, re.IGNORECASE) # Sometimes just text
            if not ans_match:
                 # look for "Given" or inside input fields if it was rendered that way
                 ans_match = re.search(r'<td>\s*([\-\d\.]+)\s*</td>', block) # highly variable
                 
            if ans_match:
                chosen = ans_match.group(1).strip()
                q_data["chosen_option"] = chosen
                
                # Parse key range "A to B"
                key = q_data["answer_key"]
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

# Output total
total_score = sum(item.get("earned_marks", 0.0) for item in data.values())

with open('c:/Users/ASUS/Desktop/HCI TEST/answer_key_with_responses.json', 'w') as f:
    json.dump(data, f, indent=4)

print(f"Total calculated score: {total_score}")
print(f"Total Attempted: {sum(1 for x in data.values() if 'Answered' in x['status'])}")
