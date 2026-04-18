import urllib.request
import re
import json

url = "https://cdn.digialm.com//per/g01/pub/585/touchstone/AssessmentQPHTMLMode1//GATE2564/GATE2564S3D9751/17706365798424516/CS26S35015284_GATE2564S3D9751E1.html"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0'})
try:
    with urllib.request.urlopen(req) as response:
        html = response.read().decode('utf-8')
        
    blocks = html.split('<div class="question-pnl"')
    questions = []
    
    for block in blocks[1:]:
        match = re.search(r'Question ID\s*:\s*</td>\s*<td[^>]*>(\d+)</td>', block)
        if match:
            qid = match.group(1)
            questions.append({"qid": qid})
        else:
            # Fallback regex
            match2 = re.search(r'(\d{10})', block)
            if match2:
                questions.append({"qid": match2.group(1)})
                
    print(f"Found {len(questions)} questions.")
    print("Sample IDs:", [q['qid'] for q in questions[:5]])
    
    # Sort them by QID numerically
    qids = sorted([int(q['qid']) for q in questions])
    print("Sorted IDs first 10:", qids[:10])
    
except Exception as e:
    print(e)
