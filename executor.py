import json
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent
WORKSPACE = BASE_DIR / "workspace"
HISTORY_FILE = BASE_DIR / "task_history.json"

ALLOWED_ACTIONS = {
    "create_directory",
    "create_file",
    "list_directory",
    "rename_file",
    "move_file",
    "organize_by_extension"
}


def safe_path(relative_path):
    if not isinstance(relative_path, str) or not relative_path.strip():
        raise ValueError("A valid relative path is required.")

    path = Path(relative_path)

    if path.is_absolute() or ".." in path.parts:
        raise ValueError("Unsafe path rejected.")

    root = WORKSPACE.resolve()
    target = (WORKSPACE / path).resolve()

    if target != root and root not in target.parents:
        raise ValueError("Path is outside the workspace.")

    return target


def run_step(step):
    if not isinstance(step, dict):
        raise ValueError("Step must be an object.")

    action = step.get("action_type")
    relative_path = step.get("path")

    if action not in ALLOWED_ACTIONS:
        raise ValueError(f"Unsupported action: {action}")

    target = safe_path(relative_path)

    if action == "create_directory":
        target.mkdir(parents=True, exist_ok=True)
        return f"Created directory: {relative_path}"

    if action == "create_file":
        if target.exists():
            raise FileExistsError(
                f"File already exists: {relative_path}"
            )

        content = step.get("content")

        if not isinstance(content, str):
            raise ValueError("File content is missing.")

        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_text(content, encoding="utf-8")

        return f"Created file: {relative_path}"

    if action == "list_directory":
        if not target.is_dir():
            raise FileNotFoundError(
                f"Directory not found: {relative_path}"
            )

        return json.dumps(
            [item.name for item in target.iterdir()],
            indent=2
        )

    if action in ("rename_file", "move_file"):
        destination_name = step.get("destination")

        if not target.exists():
            raise FileNotFoundError(
                f"Source not found: {relative_path}"
            )

        destination = safe_path(destination_name)

        if destination.exists():
            raise FileExistsError(
                f"Destination already exists: {destination_name}"
            )

        destination.parent.mkdir(parents=True, exist_ok=True)
        target.rename(destination)

        return f"Moved {relative_path} to {destination_name}"

    if action == "organize_by_extension":
        if not target.is_dir():
            raise FileNotFoundError(
                f"Directory not found: {relative_path}"
            )

        moved = 0

        for item in list(target.iterdir()):
            if item.is_file():
                extension = item.suffix.lower().lstrip(".")
                folder_name = extension or "no_extension"
                folder = target / folder_name
                folder.mkdir(exist_ok=True)

                destination = folder / item.name

                if not destination.exists():
                    item.rename(destination)
                    moved += 1

        return f"Organized {moved} files."

    raise ValueError("Unknown action.")


def execute_plan(plan):
    if isinstance(plan, str):
        plan = json.loads(plan)

    if not isinstance(plan, dict):
        raise ValueError("Invalid plan.")

    steps = plan.get("steps", [])

    if not isinstance(steps, list) or not steps:
        raise ValueError("No steps found in the plan.")

    if len(steps) > 10:
        raise ValueError("Maximum 10 steps allowed.")

    WORKSPACE.mkdir(parents=True, exist_ok=True)

    results = []
    completed = 0
    failed = 0

    for index, step in enumerate(steps, start=1):
        if not isinstance(step, dict):
            failed += 1
            results.append({
                "step": index,
                "action": "Invalid step",
                "status": "Failed",
                "result": "Step must be an object."
            })
            continue

        description = step.get("description", "Unnamed action")

        try:
            result = run_step(step)
            completed += 1

            results.append({
                "step": index,
                "action": description,
                "status": "Completed",
                "result": result
            })

        except Exception as error:
            failed += 1

            results.append({
                "step": index,
                "action": description,
                "status": "Failed",
                "result": str(error)
            })

    status = (
        "Completed" if failed == 0
        else "Completed with errors" if completed > 0
        else "Failed"
    )

    return {
        "summary": plan.get("summary", "Task execution"),
        "overall_status": status,
        "total_steps": len(steps),
        "completed_steps": completed,
        "failed_steps": failed,
        "tasks": results,
        "workspace": str(WORKSPACE.resolve()),
        "entry_file": plan.get("entry_file"),
        "run_instructions": plan.get("run_instructions")
    }


def get_history():
    if not HISTORY_FILE.exists():
        return []

    try:
        data = json.loads(
            HISTORY_FILE.read_text(encoding="utf-8")
        )
        return data if isinstance(data, list) else []

    except (OSError, json.JSONDecodeError):
        return []


def save_history(record):
    history = get_history()
    history.insert(0, record)

    HISTORY_FILE.write_text(
        json.dumps(history[:50], indent=2),
        encoding="utf-8"
    )
