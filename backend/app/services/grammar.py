import requests

LANGUAGETOOL_URL = "https://api.languagetool.org/v2/check"

def check_grammar(text):

    data = {
        "text": text,
        "language": "en-US"
    }

    response = requests.post(LANGUAGETOOL_URL, data=data)

    if response.status_code != 200:
        return {
            "grammar_errors": -1,
            "status": "Grammar check failed"
        }

    result = response.json()
    matches = result.get("matches", [])

    return {
        "grammar_errors": len(matches),
        "status": "Good" if len(matches) == 0 else "Issues Found"
    }
