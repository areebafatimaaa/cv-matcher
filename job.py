import os
import sys
from typing import Literal

from dotenv import load_dotenv
from openai import OpenAI
from pydantic import BaseModel, Field, ValidationError

PROMPT = """Extract the candidate requirements from the job advert below.

Reply with JSON only, in exactly this shape:
{"requirements": [{"text": "...", "importance": "must_have"}]}

Rules:
- "importance" is "must_have" or "nice_to_have".
- One skill or qualification per requirement, so split "React and SQL" into two.
- Only include what the advert asks for. Do not add your own.
- Leave out perks, salary and company descriptions.

Job advert:
"""


class Requirement(BaseModel):
    text: str = Field(min_length=1)
    importance: Literal["must_have", "nice_to_have"]


class Requirements(BaseModel):
    requirements: list[Requirement] = Field(min_length=1)


def parse_reply(reply):
    # Models often add words or ``` around the JSON, so keep only { ... }
    start = reply.find("{")
    end = reply.rfind("}")
    return Requirements.model_validate_json(reply[start : end + 1])


def ask_llm(prompt):
    load_dotenv()
    client = OpenAI(
        base_url=os.environ["LLM_BASE_URL"], api_key=os.environ["LLM_API_KEY"]
    )
    response = client.chat.completions.create(
        model=os.environ["LLM_MODEL"],
        messages=[{"role": "user", "content": prompt}],
        temperature=0,
    )
    return response.choices[0].message.content or ""


def extract_requirements(job_text, ask=ask_llm):
    prompt = PROMPT + job_text

    for attempt in range(2):
        try:
            return parse_reply(ask(prompt)).requirements
        except ValidationError as error:
            problem = error

    sys.exit(f"The model did not return valid requirements:\n{problem}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit("Usage: python job.py path/to/job.txt")

    with open(sys.argv[1], encoding="utf-8") as file:
        job_text = file.read()

    if not job_text.strip():
        sys.exit("The job file is empty.")

    for requirement in extract_requirements(job_text):
        print(f"[{requirement.importance}] {requirement.text}")
