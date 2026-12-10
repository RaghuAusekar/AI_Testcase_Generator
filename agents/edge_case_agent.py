from utils.llm_config import get_llm
from utils.json_utils import extract_json


def generate_edge_cases(
    requirement_text,
    analysis,
    scenarios
):
    llm = get_llm()

    prompt = f"""
You are a Senior QA Engineer.

Generate ONLY EDGE test cases.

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
Return only a valid JSON array..

Each test case MUST contain ALL fields below.

[
  {{
    "Test Case ID":"ET001",
    "Scenario":"Browser Refresh During Transaction",
    "Test Type":"Edge",
    "Preconditions":"User logged in successfully",
    "Test Steps":"1.Login 2.Start transaction 3.Refresh browser",
    "Test Data":"Amount=1000",
    "Expected Result":"Transaction state handled correctly",
    "Priority":"High",
    "Assumptions":"System supports session recovery"
  }}
]

Cover:

- Duplicate requests
- Concurrent users
- Network interruption
- Browser refresh
- Session timeout
- OTP expiry
- Large inputs
- API timeout
- Database delay
- System restart

DO NOT RETURN:

- plain text
- bullet points
- markdown
- explanation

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