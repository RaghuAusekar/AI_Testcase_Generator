from utils.llm_config import get_llm
from utils.json_utils import extract_json


def analyze_requirement(requirement_text):
    llm = get_llm()

    prompt = f"""
You are a senior QA requirement analyst.

Analyze the below user story or requirement.

Requirement:
{requirement_text}

Return only valid JSON with these keys:
- module
- requirement_summary
- user_role
- business_goal
- acceptance_criteria
- assumptions
- missing_details
- risk_areas

Keep the response simple and easy to understand.
"""

    response = llm.invoke(prompt)

    default_output = {
        "module": "Not identified",
        "requirement_summary": requirement_text,
        "user_role": "Not clearly specified",
        "business_goal": "Not clearly specified",
        "acceptance_criteria": [],
        "assumptions": [],
        "missing_details": [],
        "risk_areas": []
    }

    return extract_json(response.content, default_output)