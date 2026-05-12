from backend.services.groq_service import generate_response
from backend.prompts.base_template import build_generation_prompt


def coder_node(state):

    prompt = state["prompt"]

    plan = state["plan"]

    final_prompt = build_generation_prompt(
        prompt,
        plan
    )

    result = generate_response(
        final_prompt
    )

    return {
        "result": result
    }
