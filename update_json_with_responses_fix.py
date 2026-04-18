import json
import re

# Load the existing JSON map
with open('c:/Users/ASUS/Desktop/HCI TEST/answer_key.json', 'r') as f:
    data = json.load(f)

# Load response sheet
with open('c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html', 'r') as f:
    content = f.read()

# Initialize ALL questions with default values
for qid in data:
    data[qid]["status"] = "Not Answered"
    data[qid]["chosen_option"] = None
    data[qid]["earned_marks"] = 0.0

# Parse the response sheet using blocks
blocks = re.split(r'Q\.\s*\d+', content)

# Iterate over blocks and extract user responses
for block in blocks[1:]:
    # Extract Question ID
    id_match = re.search(r'Question ID :\s*(\d+)', block)
    if not id_match:
        continue
    
    qid = id_match.group(1)
    if qid not in data:
        continue
        
    q_data = data[qid]
    
    # Check Status
    status_match = re.search(r'Status :\s*([^\n]+)', block)
    status = status_match.group(1).strip() if status_match else "Not Answered"
    
    q_data["status"] = status
    
    if "Answered" in status:
        if q_data["question_type"] in ["MCQ", "MSQ"]:
            # Extract chosen option
            ans_match = re.search(r'Chosen Option :\s*([^\n]+)', block)
            if ans_match:
                chosen = ans_match.group(1).strip()
                q_data["chosen_option"] = chosen
                
                # Check correctness
                key = q_data["answer_key"]
                is_correct = False
                
                if q_data["question_type"] == "MCQ":
                    is_correct = (chosen == key)
                elif q_data["question_type"] == "MSQ":
                    chosen_set = set(x.strip() for x in chosen.split(','))
                    key_set = set(x.strip() for x in key.split(';'))
                    is_correct = (chosen_set == key_set)
                
                if is_correct:
                    q_data["earned_marks"] = float(q_data["marks"])
                else:
                    if q_data["question_type"] == "MCQ":
                        # Negative marking applies to MCQ
                        if q_data["marks"] == 1:
                            q_data["earned_marks"] = -1/3
                        elif q_data["marks"] == 2:
                            q_data["earned_marks"] = -2/3
                    else:
                        # MSQ has no negative marking
                        q_data["earned_marks"] = 0.0
                        
        elif q_data["question_type"] == "NAT":
            # Extract given answer
            # Usually NAT says: Given <value>\nAnswer :
            ans_match = re.search(r'Given\s+([^\n]+)', block)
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
                        q_data["earned_marks"] = 0.0 # No negative marking for NAT
                except Exception as e:
                    print(f"Error parsing NAT for {qid}: {e}")
                    q_data["earned_marks"] = 0.0

# Calculate totals
total_score = sum(item.get("earned_marks", 0.0) for item in data.values())

with open('c:/Users/ASUS/Desktop/HCI TEST/answer_key_with_responses.json', 'w') as f:
    json.dump(data, f, indent=4)

print(f"Total calculated score: {total_score}")
print("Wrote updated JSON to answer_key_with_responses.json")
