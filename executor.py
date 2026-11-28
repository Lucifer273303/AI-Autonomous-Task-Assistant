import json

def execute_plan(plan):

    try:
        data = json.loads(plan)
    except json.JSONDecodeError:
        return "Could not understand the AI plan."

    results = []

    for step in data.get("steps", []):
        results.append({
            "step": step,
            "status": "Pending approval",
            "result": "No external action performed"
        })

    return results