from backend.services.groq_service import generate_response
from backend.prompts.base_template import build_generation_prompt


def fixer_node(state):

    prompt = state["prompt"]

    error = state["error"]

    plan = state["plan"]

    fix_attempts = state.get(
        "fix_attempts",
        0
    )

    fix_prompt = f"""
    Previous generation failed.

    Error:
    {error}

    Generate the project correctly.

    User Request:
    {prompt}

    Plan:
    {plan}

    Requirements:
    - Return valid JSON only.
    - Include src/App.jsx and src/App.css.
    - App.jsx must import "./App.css".
    - The result must look polished in the browser, with no unstyled default elements.
    - CSS must include full layout, component, hover/focus, and responsive media query rules.
    - If the app uses lists, buttons, inputs, links, or checkboxes, style them intentionally.
    - Expand simple app ideas into a complete product screen with realistic sample content.

    Base template:
    {build_generation_prompt(prompt, plan)}
    """

    fixed_result = generate_response(
        fix_prompt
    )

    return {
        "result": fixed_result,
        "error": "",
        "fix_attempts": fix_attempts + 1
    }
