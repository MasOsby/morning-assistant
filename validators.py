


def validate_ai_result(result, tasks):
    valid_indices = []

    # 1. Validate response structure
    if not isinstance(result, dict):
        raise ValueError("AI response must be a dictionary")

    indices = result.get("priority_indices", [])
    tip = result.get("productivity_tip", "")

    # 2. Validate task indices
    if isinstance(indices, list):
        for index in indices:
            if (
                type(index) is int
                and 0 <= index < len(tasks)
                and index not in valid_indices
            ):
                valid_indices.append(index)

            if len(valid_indices) == 3:
                break

    # 3. Fill missing task selections
    target_count = min(3, len(tasks))

    for index in range(len(tasks)):
        if len(valid_indices) >= target_count:
            break

        if index not in valid_indices:
            valid_indices.append(index)

    # 4. Validate productivity tip
    if not isinstance(tip, str) or not tip.strip():
        if valid_indices:
            task_name = tasks[valid_indices[0]]["name"]
            tip = f"Set aside focused time to work on: {task_name}."
        else:
            tip = "Review your upcoming goals and plan your day."

    # 5. Return validated results
    return valid_indices, tip.strip()

def fallback_priorities(tasks):

    indices = list(range(min(3, len(tasks))))

    if indices:

        task_name = tasks[indices[0]]["name"]

        tip = f"Set aside focused time today to work on: {task_name}."

    else:

        tip = "Review your upcoming goals and plan your day."

    return indices, tip
