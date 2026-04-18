import json

with open('c:/Users/ASUS/Desktop/HCI TEST/answer_key.json', 'r') as f:
    key_data = f.read()

js_code = f"""
const answerKey = {key_data};

function parseHTML(html) {{
    let results = [];
    let totalScore = 0;
    let totalAttempted = 0;
    
    // Split by question panel
    const blocks = html.split('<div class="question-pnl"');
    
    // Deep copy answerKey to store user responses
    let data = JSON.parse(JSON.stringify(answerKey));
    
    for (let key in data) {{
        data[key].status = "Not Answered";
        data[key].chosen_option = null;
        data[key].earned_marks = 0.0;
        data[key].actual_master_chosen = null;
    }}
    
    for (let i = 1; i < blocks.length; i++) {{
        let block = blocks[i];
        
        let idMatch = block.match(/Question ID\\s*(?::|<\\/td>)\\s*(?:<td[^>]*>)?\\s*(2284829\\d{{3}})\\s*(?:<\\/td>|<)/i);
        if (!idMatch) idMatch = block.match(/(2284829\\d{{3}})/);
        if (!idMatch) continue;
        
        let qid = idMatch[1];
        if (!data[qid]) continue;
        
        let qData = data[qid];
        
        // Jumbling Map
        let jumbleMap = {{}};
        if (qData.question_type === "MCQ" || qData.question_type === "MSQ") {{
            ['A', 'B', 'C', 'D'].forEach(opt => {{
                let optRegex = new RegExp(opt + '\\\\.\\\\s*<img[^>]+name="[^"]+_([a-d])\\\\.png"', 'i');
                let match = block.match(optRegex);
                if (!match) {{
                    optRegex = new RegExp(opt + '\\\\.\\\\s*<img[^>]+src="[^"]+(?:[a-z0-9_]+|[A-Za-z]+)([a-d])\\\\.png"', 'i');
                    match = block.match(optRegex);
                }}
                if (match) {{
                    jumbleMap[opt] = match[1].toUpperCase();
                }} else {{
                    jumbleMap[opt] = opt; // Fallback
                }}
            }});
        }}
        
        let statusMatch = block.match(/Status\\s*:\\s*<\\/td>\\s*<td[^>]*>([^<]+)<\\/td>/i);
        let status = "Not Answered";
        if (statusMatch) {{
            status = statusMatch[1].trim();
            qData.status = status;
        }}
        
        // Fix: Exclude "Not Answered"
        let isAttempted = status.includes("Answered") && !status.includes("Not Answered");
        
        if (isAttempted) {{
            if (qData.question_type === "MCQ" || qData.question_type === "MSQ") {{
                let ansMatch = block.match(/Chosen Option\\s*:\\s*(?:<\\/td>)?\\s*<td[^>]*>([^<]+)<\\/td>/i);
                if (ansMatch && ansMatch[1].trim() !== '--') {{
                    let chosen = ansMatch[1].trim();
                    qData.chosen_option = chosen;
                    
                    let masterChosenArray = [];
                    chosen.toUpperCase().split(',').forEach(ans => {{
                         let normalized = ans.trim();
                         masterChosenArray.push(jumbleMap[normalized] || normalized);
                    }});
                    
                    let actualMasterChosenStr = masterChosenArray.join(',');
                    qData.actual_master_chosen = actualMasterChosenStr;
                    
                    let key = String(qData.answer_key).toUpperCase();
                    let isCorrect = false;
                    
                    if (qData.question_type === "MCQ") {{
                        isCorrect = (actualMasterChosenStr === key);
                    }} else if (qData.question_type === "MSQ") {{
                        let chosenSet = new Set(masterChosenArray);
                        let keySet = new Set(key.split(';').map(x => x.trim()));
                        isCorrect = (chosenSet.size === keySet.size && [...chosenSet].every(x => keySet.has(x)));
                    }}
                    
                    if (isCorrect) {{
                        qData.earned_marks = parseFloat(qData.marks);
                    }} else {{
                        if (qData.question_type === "MCQ") {{
                            if (qData.marks == 1) qData.earned_marks = -1/3;
                            else if (qData.marks == 2) qData.earned_marks = -2/3;
                        }} else {{
                            qData.earned_marks = 0.0;
                        }}
                    }}
                }}
            }} else if (qData.question_type === "NAT") {{
                let ansMatch = block.match(/Given Answer\\s*:\\s*<\\/td>\\s*<td[^>]*>([\\-\\d\\.]+|--)<\\/td>/i);
                if (ansMatch && ansMatch[1].trim() !== '--') {{
                    let chosen = ansMatch[1].trim();
                    qData.chosen_option = chosen;
                    qData.actual_master_chosen = chosen;
                    
                    let key = String(qData.answer_key);
                    try {{
                        let chosenVal = parseFloat(chosen);
                        let keyParts = key.split('to');
                        let minVal = parseFloat(keyParts[0].trim());
                        let maxVal = parseFloat(keyParts[1].trim());
                        
                        if (!isNaN(chosenVal) && chosenVal >= minVal && chosenVal <= maxVal) {{
                            qData.earned_marks = parseFloat(qData.marks);
                        }} else {{
                            qData.earned_marks = 0.0;
                        }}
                    }} catch (e) {{
                        console.error(e);
                    }}
                }}
            }}
        }} else {{
            // If they didn't attempt or marked for review without answering
            qData.chosen_option = null;
            qData.earned_marks = 0.0;
        }}
    }}
    
    let questions = Object.keys(data).map(k => ({{id: k, ...data[k]}}));
    questions.sort((a, b) => a.question_number - b.question_number);
    
    let totalPos = 0;
    let totalNeg = 0;
    questions.forEach(q => {{
        totalScore += q.earned_marks;
        if (q.earned_marks > 0) totalPos += q.earned_marks;
        if (q.earned_marks < 0) totalNeg += q.earned_marks;
        // Accurate attempted definition
        let isAttempted = q.status.includes("Answered") && !q.status.includes("Not Answered");
        if (isAttempted && q.chosen_option !== null) totalAttempted++;
    }});
    
    return {{
        questions,
        totalScore,
        totalPos,
        totalNeg,
        totalAttempted
    }};
}}

// UI Binding functions
document.getElementById('calculate-btn').addEventListener('click', () => {{
    const htmlText = document.getElementById('html-input').value;
    if (!htmlText || htmlText.trim() === "") {{
        alert("Please paste your response sheet HTML first.");
        return;
    }}
    
    const results = parseHTML(htmlText);
    renderResults(results);
}});

document.getElementById('file-upload').addEventListener('change', (e) => {{
    const file = e.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = function(evt) {{
        document.getElementById('html-input').value = evt.target.result;
    }};
    reader.readAsText(file);
}});

function renderResults(results) {{
    document.getElementById('score-card').style.display = 'block';
    
    document.getElementById('total-score').innerText = results.totalScore.toFixed(2);
    document.getElementById('total-attempted').innerText = results.totalAttempted;
    document.getElementById('total-positive').innerText = '+' + results.totalPos.toFixed(2);
    document.getElementById('total-negative').innerText = results.totalNeg.toFixed(2);
    
    const tbody = document.getElementById('analysis-tbody');
    tbody.innerHTML = '';
    
    results.questions.forEach(q => {{
        const tr = document.createElement('tr');
        
        let correctStr = (q.chosen_option === null) ? 'Unattempted' : (q.earned_marks > 0 ? 'Correct' : (q.earned_marks < 0 ? 'Incorrect' : 'Incorrect/No Negative'));
        let badgeClass = '';
        if (correctStr === 'Correct') badgeClass = 'badge-success';
        else if (correctStr === 'Unattempted') badgeClass = 'badge-neutral';
        else badgeClass = 'badge-danger';
        
        let displayAns = q.chosen_option || '--';
        if (q.actual_master_chosen && q.actual_master_chosen !== q.chosen_option && (q.question_type === "MCQ" || q.question_type === "MSQ")) {{
             displayAns += ` (Mapped to Master: ${{q.actual_master_chosen}})`;
        }}
        
        tr.innerHTML = `
            <td>Q.${{q.question_number}}</td>
            <td>${{q.question_type}}</td>
            <td>${{q.answer_key}}</td>
            <td>${{displayAns}}</td>
            <td>${{q.marks}}</td>
            <td class="font-bold">${{q.earned_marks.toFixed(2)}}</td>
            <td><span class="badge ${{badgeClass}}">${{correctStr}}</span></td>
        `;
        tbody.appendChild(tr);
    }});
    
    document.getElementById('score-card').scrollIntoView({{ behavior: 'smooth' }});
}}
"""

with open('c:/Users/ASUS/Desktop/HCI TEST/gate-score-calculator/script.js', 'w') as f:
    f.write(js_code)

print("Generated script.js")
