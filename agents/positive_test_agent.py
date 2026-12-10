from utils.llm_config import get_llm
from utils.json_utils import extract_json


def generate_positive_test_cases(
    requirement_text,
    analysis,
    scenarios,
    rag_context
):
    llm = get_llm()

    prompt = f"""
You are a Senior QA Automation Engineer.

Generate ONLY POSITIVE test cases.

Requirement:
{requirement_text}

Requirement Analysis:
{analysis}

Scenarios:
{scenarios}

Context:
{rag_context}

IMPORTANT:

Return ONLY a valid JSON array.

Generate exactly 3 detailed test cases.

Keep all test case fields populated.
Return only a valid JSON array.

Every test case MUST contain ALL fields below.

[
  {{
    "Test Case ID":"PT001",
    "Scenario":"Successful Fund Transfer",
    "Test Type":"Positive",
    "Preconditions":"User logged in successfully",
    "Test Steps":"1.Login 2.Select Account 3.Transfer Funds",
    "Test Data":"Source=123456 Beneficiary=987654 Amount=1000",
    "Expected Result":"Funds transferred successfully",
    "Priority":"High",
    "Assumptions":"Beneficiary exists"
  }}
]

DO NOT RETURN:

- plain text
- explanations
- markdown
- bullet points

ONLY return JSON.
"""

    response = llm.invoke(prompt)
    

    default_output = []

    test_cases = extract_json(
        response.content,
        default_output
    )

    if not isinstance(test_cases, list):
        return []

    valid_test_cases = []

    for case in test_cases:

        if isinstance(case, dict):

            valid_test_cases.append(case)

    return valid_test_cases