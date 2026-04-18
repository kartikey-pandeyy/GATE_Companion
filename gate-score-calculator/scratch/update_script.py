import json
import re
import os

with open("shift1_key.json", "r") as f:
    shift1 = f.read()

# Read the original answerKey from script.js
with open("c:/Users/ASUS/Desktop/HCI TEST/gate-score-calculator/script.js", "r") as f:
    script_content = f.read()

# Extract answerKey object
match = re.search(r'const answerKey = ({.*?});', script_content, re.DOTALL)
if match:
    shift2 = match.group(1)
    
    # Create the new definitions
    new_keys = f"""const answerKeys = {{
    "1": {shift1},
    "2": {shift2}
}};"""

    # Replace the old const answerKey definition in script_content
    # And replace 'let data = JSON.parse(JSON.stringify(answerKey));'
    # with 'let answerKey = answerKeys[selectedShift]; let data = JSON.parse(JSON.stringify(answerKey));'
    
    updated_content = script_content.replace(match.group(0), new_keys)
    
    updated_content = updated_content.replace(
        'let data = JSON.parse(JSON.stringify(answerKey));',
        'let data = JSON.parse(JSON.stringify(answerKey));' # Wait, need to pass selectedShift to parseHTML
    )
    
    # Let's fix parseHTML signature
    updated_content = updated_content.replace(
        'function parseHTML(html) {',
        'function parseHTML(html, selectedShift) {\n    const answerKey = answerKeys[selectedShift];'
    )
    
    # Fix regex for QID
    updated_content = updated_content.replace(
        r'block.match(/Question ID\s*(?::|<\/td>)\s*(?:<td[^>]*>)?\s*(2284829\d{3})\s*(?:<\/td>|<)/i)',
        r'block.match(/Question ID\s*(?::|<\/td>)\s*(?:<td[^>]*>)?\s*(\d{10,11})\s*(?:<\/td>|<)/i)'
    )
    updated_content = updated_content.replace(
        r'block.match(/(2284829\d{3})/)',
        r'block.match(/(\d{10,11})/'
    )
    
    # Fix UI Binding to pass selectedShift
    updated_content = updated_content.replace(
        'const results = parseHTML(htmlText);',
        'const shiftSelect = document.getElementById("shift-select");\n        const selectedShift = shiftSelect ? shiftSelect.value : "2";\n        const results = parseHTML(htmlText, selectedShift);'
    )
    
    with open("c:/Users/ASUS/Desktop/HCI TEST/gate-score-calculator/script.js", "w") as f:
        f.write(updated_content)
        
    print("Successfully updated script.js!")
else:
    print("Could not find answerKey in script.js")
