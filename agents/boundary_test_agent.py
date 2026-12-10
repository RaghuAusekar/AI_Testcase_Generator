from utils.llm_config import get_llm
from utils.json_utils import extract_json


def generate_boundary_test_cases(
    requirement_text,
    analysis,
    scenarios
):
    llm = get_llm()

    prompt = f"""
You are a Senior QA Engineer.

Generate ONLY BOUNDARY VALUE test cases.

Requirement:
{requirement_text}

Requirement Analysis:
{analysis}

Scenarios:
{scenarios}

IMPORTANT:

Return ONLY valid JSON.

Generate exactly 3 detailed test cases.

Keep all test case fields populated.
Return only a valid JSON array.

Each test case MUST contain ALL fields below.

[
  {{
    "Test Case ID":"BT001",
    "Scenario":"Transfer minimum allowed amount",
    "Test Type":"Boundary",
    "Preconditions":"User logged in successfully",
    "Test Steps":"1.Login 2.Enter minimum amount 3.Submit",
    "Test Data":"Amount=1",
    "Expected Result":"Transaction processed successfully",
    "Priority":"High",
    "Assumptions":"Account exists"
  }}
]

Cover:

- Minimum value
- Maximum value
- One below minimum
- One above maximum
- Minimum length
- Maximum length
- Zero value
- Boundary dates
- Numeric limits
- Character limits

DO NOT RETURN:

- markdown
- explanation
- bullet points
- text

Return ONLY JSON.
"""

    response = llm.invoke(prompt)

    test_cases = extract_json(
        response.content,
        []
    )

    if not isinstance(test_cases, list):
        return []

    valid_cases = []

    for case in test_cases:
        if isinstance(case, dict):
            valid_cases.append(case)

    return valid_cases