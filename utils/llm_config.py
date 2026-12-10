import os
from dotenv import load_dotenv
from langchain_groq import ChatGroq

load_dotenv()


def get_llm():

    api_key = os.getenv("GROQ_API_KEY")

    model_name = os.getenv(
        "GROQ_MODEL",
        "openai/gpt-oss-120b"
    )

    if not api_key:
        raise ValueError(
            "GROQ_API_KEY is missing in .env"
        )

    return ChatGroq(
        api_key=api_key,
        model=model_name,
        temperature=0.2,
        max_tokens=3000,
        max_retries=2
    )