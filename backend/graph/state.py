from typing import TypedDict


class GraphState(TypedDict, total=False):

    prompt: str

    plan: str

    result: dict

    error: str

    fix_attempts: int
