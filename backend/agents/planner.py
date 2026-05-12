def planner_node(state):

    prompt = state["prompt"].strip()

    plan = f"""
    Build a polished React app preview for this request: {prompt}

    Include a complete product-style screen with:
    - clear page structure and visual hierarchy
    - realistic sample data tailored to the request
    - styled controls, cards, navigation, and empty/loading states where useful
    - responsive layout behavior for desktop and mobile
    - CSS-only visuals or charts when the app needs data presentation

    Avoid a minimal demo. The preview should feel ready to show inside an AI app
    builder workspace.
    """

    return {
        "plan": plan,
        "fix_attempts": 0
    }
