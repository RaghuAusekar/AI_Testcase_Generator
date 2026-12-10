import json
import re


def extract_json(response_text, default_value):
    if not response_text:
        return default_value

    try:
        return json.loads(response_text)
    except Exception:
        pass

    try:
        cleaned_text = response_text.strip()

        cleaned_text = cleaned_text.replace("```json", "")
        cleaned_text = cleaned_text.replace("```", "")
        cleaned_text = cleaned_text.strip()

        json_match = re.search(r"(\{.*\}|\[.*\])", cleaned_text, re.DOTALL)

        if json_match:
            return json.loads(json_match.group(1))

    except Exception:
        return default_value

    return default_value