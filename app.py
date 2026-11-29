
import json
import gradio as gr

from planner import (
    generate_plan,
    load_model,
    get_model_status,
    MODEL_OPTIONS,
    DEFAULT_MODEL
)

from executor import (
    execute_plan,
    save_history,
    get_history,
    WORKSPACE
)

MODEL_NAMES = list(MODEL_OPTIONS.keys())

DEFAULT_MODEL_NAME = next(
    (
        name for name, model_id in MODEL_OPTIONS.items()
        if model_id == DEFAULT_MODEL
    ),
    MODEL_NAMES[0]
)


def load_selected_model(model_name):
    try:
        message = load_model(MODEL_OPTIONS[model_name])
        return f"{message}\n{get_model_status()}"
    except Exception as error:
        return f"Model loading error: {error}"


def generate_task(message, model_name):
    if not message or not message.strip():
        return None, None, "Please enter a task."

    try:
        plan = generate_plan(
            message.strip(),
            model_id=MODEL_OPTIONS[model_name]
        )
        return plan, plan, "Plan generated. Review it before approval."

    except Exception as error:
        return None, None, f"Planning error: {error}"


def approve_and_execute(plan):
    if not plan:
        return None, "Generate a plan first.", get_history()

    try:
        result = execute_plan(plan)
        save_history(result)

        report = json.dumps(result, indent=2)

        if result.get("run_instructions"):
            report += "\n\nRUN INSTRUCTIONS:\n"
            report += result["run_instructions"]

        return result, report, get_history()

    except Exception as error:
        return None, f"Execution error: {error}", get_history()


def reject_plan(plan):
    if not plan:
        return None, "There is no plan to reject.", get_history()

    record = {
        "summary": plan.get("summary", "Rejected task"),
        "overall_status": "Rejected",
        "total_steps": len(plan.get("steps", [])),
        "completed_steps": 0,
        "failed_steps": 0,
        "tasks": []
    }

    save_history(record)
    return None, "Plan rejected. No files were created.", get_history()


def refresh_history():
    return get_history()


with gr.Blocks(
    title="AI Autonomous Task Assistant",
    theme=gr.themes.Soft()
) as demo:

    plan_state = gr.State(None)

    gr.Markdown("""
    # 🤖 AI Autonomous Task Assistant
    Create Python programs and manage files with local Hugging Face AI.
    """)

    with gr.Tab("AI Dashboard"):
        gr.Markdown("## AI Model Configuration")

        model_selector = gr.Dropdown(
            choices=MODEL_NAMES,
            value=DEFAULT_MODEL_NAME,
            label="Select Hugging Face Model"
        )

        load_button = gr.Button(
            "Download / Load Model",
            variant="primary"
        )

        model_status = gr.Textbox(
            label="Model Status",
            value="No model loaded. Click Download / Load Model.",
            interactive=False
        )

        load_button.click(
            fn=load_selected_model,
            inputs=model_selector,
            outputs=model_status
        )

        gr.Markdown("---")
        gr.Markdown("## Create a Task")

        task_input = gr.Textbox(
            label="Describe your task",
            placeholder="Example: Create a Python maze game with 5 playable levels",
            lines=4
        )

        generate_button = gr.Button(
            "Generate Task Plan",
            variant="primary"
        )

        status = gr.Textbox(
            label="Task Status",
            interactive=False
        )

        plan_output = gr.JSON(label="AI Generated Plan")

        with gr.Row():
            approve_button = gr.Button(
                "Approve & Create Files",
                variant="primary"
            )
            reject_button = gr.Button(
                "Reject Plan",
                variant="stop"
            )

        execution_output = gr.Code(
            label="Execution Report",
            language="json"
        )

    with gr.Tab("Task History"):
        history_output = gr.JSON(label="Previous Tasks")
        refresh_button = gr.Button("Refresh History")

    generate_button.click(
        fn=generate_task,
        inputs=[task_input, model_selector],
        outputs=[plan_state, plan_output, status]
    )

    approve_button.click(
        fn=approve_and_execute,
        inputs=plan_state,
        outputs=[plan_state, execution_output, history_output]
    )

    reject_button.click(
        fn=reject_plan,
        inputs=plan_state,
        outputs=[plan_state, status, history_output]
    )

    refresh_button.click(
        fn=refresh_history,
        inputs=None,
        outputs=history_output
    )

    gr.Markdown("""
    ---
    **AI Engine:** Hugging Face Transformers  
    **Inference:** Local computer  
    **File operations:** Approval required
    """)


if __name__ == "__main__":
    print("Starting AI Autonomous Task Assistant...")
    print("Workspace:", WORKSPACE.resolve())

    demo.queue().launch(
        server_name="127.0.0.1",
        server_port=7860
    )
