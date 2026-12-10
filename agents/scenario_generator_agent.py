from utils.llm_config import get_llm
from utils.json_utils import extract_json


def generate_scenarios(requirement_text, analysis, rag_context):
    llm = get_llm()

    prompt = f"""
You are a QA scenario generation expert.

Generate functional test scenarios for the given requirement.

Requirement:
{requirement_text}

Requirement Analysis:
{analysis}

Relevant RAG Context:
{rag_context}

Return only valid JSON list.

Each item should contain:
- scenario_id
- scenario_title
- scenario_description
- priority

Generate simple and practical scenarios.
"""

    response = llm.invoke(prompt)

    return extract_json(response.content, [])