import re


def polish_css(css: str) -> str:

    replacements = {
        r"background-color:\s*#333\b": "background-color: #243042",
        r"background-color:\s*#4caf50\b": "background-color: #2563eb",
        r"box-shadow:\s*0\s+0\s+10px[^;]*": "box-shadow: 0 16px 40px rgba(15, 23, 42, 0.12)",
        r"max-width:\s*800px": "max-width: 1120px",
    }

    for pattern, replacement in replacements.items():

        css = re.sub(
            pattern,
            replacement,
            css,
            flags=re.IGNORECASE
        )

    return css


def validator_node(state):

    result = state["result"]
    prompt = state["prompt"].lower()

    try:

        if "files" not in result:
            raise ValueError(
                "Missing files key"
            )

        if not isinstance(
            result["files"],
            list
        ):
            raise ValueError(
                "files must be list"
            )

        for file in result["files"]:

            if "path" not in file:
                raise ValueError(
                    "Missing path"
                )

            if "content" not in file:
                raise ValueError(
                    "Missing content"
                )

        file_paths = {
            file["path"]
            for file in result["files"]
        }

        if "src/App.jsx" not in file_paths:

            raise ValueError(
                "Missing src/App.jsx"
            )

        if "src/App.css" not in file_paths:

            raise ValueError(
                "Missing src/App.css"
            )

        app_file = next(
            file
            for file in result["files"]
            if file["path"] == "src/App.jsx"
        )

        css_file = next(
            file
            for file in result["files"]
            if file["path"] == "src/App.css"
        )

        css_file["content"] = polish_css(
            css_file["content"]
        )

        if "./App.css" not in app_file["content"]:

            raise ValueError(
                "src/App.jsx must import ./App.css"
            )

        if len(css_file["content"].strip()) < 240 or "{" not in css_file["content"]:

            raise ValueError(
                "src/App.css is missing meaningful styles"
            )

        if "@media" not in css_file["content"]:

            raise ValueError(
                "src/App.css must include responsive media queries"
            )

        if "<ul>" in app_file["content"] and "list-style" not in css_file["content"]:

            raise ValueError(
                "Lists must be intentionally styled"
            )

        if "type=\"checkbox\"" in app_file["content"] and "checkbox" not in css_file["content"]:

            raise ValueError(
                "Checkbox controls must be custom styled"
            )

        weak_css_patterns = [
            "background-color: #333",
            "background-color: #4caf50",
            "box-shadow: 0 0 10px",
            "max-width: 800px",
        ]

        css_lower = css_file["content"].lower()

        for pattern in weak_css_patterns:

            if pattern in css_lower:

                raise ValueError(
                    f"CSS uses weak tutorial-style pattern: {pattern}"
                )

        is_task_app = any(
            keyword in prompt
            for keyword in [
                "todo",
                "task",
                "kanban",
                "planner",
            ]
        )

        if not is_task_app:

            forbidden_task_markers = [
                "add task",
                "task-list",
                "task-item",
                "task-row",
                "task-checkbox",
                "task-remove",
                "setTasks",
            ]

            combined_content = (
                app_file["content"]
                + "\n"
                + css_file["content"]
            ).lower()

            for marker in forbidden_task_markers:

                if marker.lower() in combined_content:

                    raise ValueError(
                        "Generated app included unrelated task-manager UI"
                    )

        if is_task_app:

            combined_content = (
                app_file["content"]
                + "\n"
                + css_file["content"]
            ).lower()

            if "task" not in combined_content and "todo" not in combined_content:

                raise ValueError(
                    "Task app must include task-oriented UI"
                )

            if "<span>{task.title}</span>" in app_file["content"]:

                raise ValueError(
                    "Task rows must not render raw adjacent spans"
                )

            if "type='checkbox'" in app_file["content"] or "type=\"checkbox\"" in app_file["content"]:

                if "onChange" not in app_file["content"]:

                    raise ValueError(
                        "Task checkbox controls must update React state with onChange"
                    )

            if "Add Task" in app_file["content"] or "add task" in app_file["content"].lower():

                if "value=" not in app_file["content"] or "setTasks" not in app_file["content"]:

                    raise ValueError(
                        "Quick-add task input must be controlled and add tasks with setTasks"
                    )

            if "Remove" in app_file["content"] or "delete" in app_file["content"].lower():

                if "filter(" not in app_file["content"] or "setTasks" not in app_file["content"]:

                    raise ValueError(
                        "Remove task controls must delete items from React state"
                    )

            if any(
                hardcoded_stat in app_file["content"]
                for hardcoded_stat in [
                    "<div className='value'>3</div>",
                    '<div className="value">3</div>',
                    "<div className='value'>2</div>",
                    '<div className="value">2</div>',
                    "<div className='value'>1</div>",
                    '<div className="value">1</div>',
                ]
            ):

                raise ValueError(
                    "Task stats must be calculated from React state, not hardcoded"
                )

        return {
            "result": result,
            "error": ""
        }

    except Exception as e:

        return {
            "result": result,
            "error": str(e)
        }
