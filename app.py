import os
import gradio as gr

from dotenv import load_dotenv
from planner import create_plan
from executor import execute_plan

load_dotenv()

def chatbot(message, history):

    if not os.getenv("HF_TOKEN"):
        return "Please configure your Hugging Face token."

    try:
        plan = create_plan(message)
        results = execute_plan(plan)

        return (
            "### AI Task Plan\n"
            + plan
            + "\n\n### Execution Status\n"
            + str(results)
        )

    except Exception as e:
        return f"Error: {str(e)}"


demo = gr.ChatInterface(
    fn=chatbot,
    title="AI Task Assistant",
    description="Give instructions and let AI prepare your workflow."
)

demo.launch()