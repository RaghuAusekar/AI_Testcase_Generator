from utils.llm_config import get_llm
from utils.json_utils import extract_json


def generate_negative_test_cases(
    requirement_text,
    analysis,
    scenarios
):
    llm = get_llm()

    prompt = f"""
You are a Senior QA Engineer.

Generate ONLY NEGATIVE test cases.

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
    "Test Case ID":"NT001",
    "Scenario":"Invalid OTP Entry",
    "Test Type":"Negative",
    "Preconditions":"User logged in successfully",
    "Test Steps":"1.Login 2.Enter invalid OTP",
    "Test Data":"OTP=111111",
    "Expected Result":"Transaction is rejected",
    "Priority":"High",
    "Assumptions":"User account is active"
  }}
]

Focus on:

- Invalid input
- Blank values
- Wrong OTP
- Invalid account
- Unauthorized access
- Invalid state
- Duplicate submission
- Special characters
- Insufficient balance
- Expired session

DO NOT RETURN:

- text
- explanation
- markdown
- bullet points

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