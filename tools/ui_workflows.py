from tools.windows_ui import execute_ui_action


def execute_ui_workflow(
    title_query: str,
    actions: list[dict],
) -> dict:
    """
    Execute an ordered sequence of UI actions.

    Authorization must happen before calling this function.
    """

    if not actions:
        raise ValueError("Workflow cannot be empty.")

    if len(actions) > 20:
        raise ValueError("Workflow exceeds 20 actions.")

    results = []

    for index, step in enumerate(actions, start=1):
        name_query = step["name_query"]
        action = step["action"]
        value = step.get("value")

        try:
            result = execute_ui_action(
                title_query=title_query,
                name_query=name_query,
                action=action,
                value=value,
            )

            results.append({
                "step": index,
                "control": name_query,
                "result": result,
            })

        except Exception as error:
            return {
                "status": "failed",
                "failed_step": index,
                "error": str(error),
                "completed_steps": results,
            }

    return {
        "status": "actions_executed",
        "completed_steps": results,
    }