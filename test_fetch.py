import urllib.request
import sys

url = "https://cdn.digialm.com//per/g01/pub/585/touchstone/AssessmentQPHTMLMode1//GATE2565/GATE2565S4D10007/17706385872637665/CS26S43051207_GATE2565S4D10007E1.html"
req = urllib.request.Request(url, headers={'User-Agent': 'Mozilla/5.0 (Macintosh; Intel Mac OS X 10_15_7) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'})

try:
    with urllib.request.urlopen(req) as response:
        content = response.read().decode('utf-8')
        print(f"Content length: {len(content)}")
        with open("c:/Users/ASUS/Desktop/HCI TEST/digialm_download.html", "w") as f:
            f.write(content)
except Exception as e:
    print(e)
