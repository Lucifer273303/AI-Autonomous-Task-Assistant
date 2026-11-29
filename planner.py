
import os
import json
import re
import gc
import threading

import torch
from transformers import AutoTokenizer, AutoModelForCausalLM
from dotenv import load_dotenv

load_dotenv()

DEFAULT_MODEL = os.getenv(
    "HF_MODEL",
    "Qwen/Qwen2.5-0.5B-Instruct"
)

MODEL_OPTIONS = {
    "Qwen 2.5 0.5B (Recommended for 8 GB RAM)":
        "Qwen/Qwen2.5-0.5B-Instruct",
    "Qwen 2.5 1.5B":
        "Qwen/Qwen2.5-1.5B-Instruct"
}

tokenizer = None
model = None
loaded_model_id = None
model_lock = threading.Lock()


def load_model(model_id=DEFAULT_MODEL):
    global tokenizer, model, loaded_model_id

    with model_lock:
        if model is not None and loaded_model_id == model_id:
            return f"Model already loaded: {model_id}"

        # Release a previously loaded model before switching.
        if model is not None:
            del model
            del tokenizer
            model = None
            tokenizer = None
            loaded_model_id = None
            gc.collect()

            if torch.cuda.is_available():
                torch.cuda.empty_cache()

        print(f"Downloading/loading Hugging Face model: {model_id}")

        tokenizer = AutoTokenizer.from_pretrained(
            model_id,
            trust_remote_code=False
        )

        model = AutoModelForCausalLM.from_pretrained(
            model_id,
            torch_dtype=torch.float32,
            low_cpu_mem_usage=True,
            trust_remote_code=False
        )

        model.to("cpu")
        model.eval()
        loaded_model_id = model_id

        return f"Model loaded successfully: {model_id}"


def get_model_status():
    if model is None:
        return "No model loaded. Click Load Model."

    return f"Loaded locally: {loaded_model_id}"


def maze_game_code():
    return r'''
LEVELS = [
    [
        "##########",
        "#S       #",
        "####### ##",
        "#        #",
        "# ###### #",
        "#       E#",
        "##########",
    ],
    [
        "##########",
        "#S#      #",
        "# # #### #",
        "# #      #",
        "# ###### #",
        "#       E#",
        "##########",
    ],
    [
        "##########",
        "#S       #",
        "### ######",
        "#        #",
        "# ###### #",
        "#       E#",
        "##########",
    ],
    [
        "##########",
        "#S       #",
        "# ###### #",
        "#        #",
        "######## #",
        "#       E#",
        "##########",
    ],
    [
        "##########",
        "#S#      #",
        "# # #### #",
        "# #      #",
        "# ###### #",
        "#       E#",
        "##########",
    ],
]


def find_position(maze, symbol):
    for r, row in enumerate(maze):
        for c, cell in enumerate(row):
            if cell == symbol:
                return (r, c)
    return None


def show_maze(maze, player):
    print()
    for r, row in enumerate(maze):
        line = ""
        for c, cell in enumerate(row):
            line += "P" if (r, c) == player else cell
        print(line)
    print()


def play_level(level_number, maze):
    player = find_position(maze, "S")
    exit_position = find_position(maze, "E")

    print(f"\n========== LEVEL {level_number} ==========")
    print("Reach E to complete the level.")
    print("W = Up | S = Down | A = Left | D = Right")
    print("Q = Quit")

    directions = {
        "w": (-1, 0),
        "s": (1, 0),
        "a": (0, -1),
        "d": (0, 1),
    }

    while True:
        show_maze(maze, player)
        move = input("Your move: ").strip().lower()

        if move == "q":
            print("You quit the game.")
            return False

        if move not in directions:
            print("Enter W, A, S, D or Q.")
            continue

        dr, dc = directions[move]
        nr = player[0] + dr
        nc = player[1] + dc

        if nr < 0 or nr >= len(maze) or nc < 0 or nc >= len(maze[nr]):
            print("You cannot move outside the maze.")
            continue

        if maze[nr][nc] == "#":
            print("Wall! Try another direction.")
            continue

        player = (nr, nc)

        if player == exit_position:
            show_maze(maze, player)
            print(f"Level {level_number} completed!")
            return True


def main():
    print("=" * 40)
    print("       FIVE LEVEL MAZE GAME")
    print("=" * 40)
    print("Find the exit marked E.")
    input("Press Enter to start...")

    for number, maze in enumerate(LEVELS, start=1):
        if not play_level(number, maze):
            print("Thanks for playing!")
            return

        if number < len(LEVELS):
            input("Press Enter for the next level...")

    print("\nCONGRATULATIONS!")
    print("You completed all five levels!")


if __name__ == "__main__":
    main()
'''


def create_maze_plan():
    return {
        "summary": "Create a playable Python maze game with five levels",
        "steps": [
            {
                "step": 1,
                "action_type": "create_directory",
                "path": "maze_game",
                "description": "Create the maze game directory"
            },
            {
                "step": 2,
                "action_type": "create_file",
                "path": "maze_game/maze_game.py",
                "description": "Create the complete five-level maze game",
                "content": maze_game_code()
            }
        ],
        "entry_file": "maze_game/maze_game.py",
        "run_instructions":
            "Run: python workspace/maze_game/maze_game.py",
        "requires_approval": True,
        "overall_status": "Waiting for approval"
    }


def extract_json(text):
    text = text.strip()

    try:
        return json.loads(text)
    except json.JSONDecodeError:
        pass

    match = re.search(r"\{.*\}", text, re.DOTALL)

    if not match:
        raise ValueError("The model did not return valid JSON.")

    return json.loads(match.group())


def generate_plan(user_request, model_id=None):
    selected_model = model_id or DEFAULT_MODEL

    request = user_request.lower()

    if "maze" in request and (
        "5" in request or "five" in request
    ):
        return create_maze_plan()

    if model is None or loaded_model_id != selected_model:
        load_model(selected_model)

    system_prompt = """
You are an AI task planner.

Return ONLY valid JSON. Do not use Markdown.

Required format:
{
  "summary": "Task summary",
  "steps": [
    {
      "step": 1,
      "action_type": "create_directory",
      "path": "folder",
      "description": "Create a folder"
    },
    {
      "step": 2,
      "action_type": "create_file",
      "path": "folder/program.py",
      "description": "Create a Python program",
      "content": "complete Python source code"
    }
  ],
  "requires_approval": true,
  "overall_status": "Waiting for approval"
}

Allowed actions:
create_directory
create_file
list_directory
rename_file
move_file
organize_by_extension

Rules:
1. If asked to create a program, create a complete runnable source file.
2. Creating only folders is not sufficient for a program request.
3. Include complete source code in the content field.
4. Do not use pass, TODO or unfinished functions.
5. Avoid infinite loops.
6. Give games a clear exit option.
7. Use relative paths only.
8. Never use '..' or absolute paths.
9. Maximum 10 steps.
10. Every step must be a JSON object.
11. Do not execute commands or arbitrary code.
12. Do not overwrite existing files.
"""

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_request}
    ]

    prompt = tokenizer.apply_chat_template(
        messages,
        tokenize=False,
        add_generation_prompt=True
    )

    inputs = tokenizer(
        prompt,
        return_tensors="pt",
        truncation=True,
        max_length=2048
    )

    with model_lock, torch.inference_mode():
        output = model.generate(
            **inputs,
            max_new_tokens=1000,
            do_sample=False,
            pad_token_id=tokenizer.eos_token_id,
            eos_token_id=tokenizer.eos_token_id
        )

    generated_tokens = output[0][inputs["input_ids"].shape[1]:]

    answer = tokenizer.decode(
        generated_tokens,
        skip_special_tokens=True
    )

    plan = extract_json(answer)

    if not isinstance(plan, dict):
        raise ValueError("Invalid plan returned by the model.")

    steps = plan.get("steps")

    if not isinstance(steps, list) or not steps or len(steps) > 10:
        raise ValueError("The model returned an invalid steps list.")

    for index, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            raise ValueError(f"Step {index} is not a valid object.")

        step["step"] = index
        step["status"] = "Pending approval"

    plan["requires_approval"] = True
    plan["overall_status"] = "Waiting for approval"

    return plan
