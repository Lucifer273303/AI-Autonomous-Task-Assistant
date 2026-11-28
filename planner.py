import os
import json
from huggingface_hub import InferenceClient

client = InferenceClient(
    api_key=os.getenv("HF_TOKEN")
)

MODEL = os.getenv(
    "HF_MODEL",
    "Qwen/Qwen2.5-7B-Instruct"
)

def create_plan(task):

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": """
                You are an AI task planner.
                Break user requests into steps.
                Return JSON with:
                summary, steps, requires_approval.
                Never invent completed actions.
                """
            },
            {
                "role": "user",
                "content": task
            }
        ],
        temperature=0.3
    )

    return response.choices[0].message.content