def build_generation_prompt(user_prompt: str, plan: str) -> str:

    app_guidance = build_app_guidance(
        user_prompt
    )

    return f"""
Generate a production-quality React preview for an AI app builder.

USER REQUEST:
{user_prompt}

PRODUCT PLAN:
{plan}

REQUIRED:
- Return strict JSON only.
- Include src/App.jsx and src/App.css.
- App.jsx imports "./App.css".
- React function components/hooks only. No external packages, images, routers, or CSS frameworks.
- Build the app the user requested. Do not reuse examples from another app category.
- Complete one polished screen or flow, not a toy demo.
- Use realistic sample data only when the app needs data.
- Wire visible controls to React state. Buttons, filters, toggles, tabs, forms, and checkboxes should do something meaningful.
- Style all buttons, inputs, selects, checkboxes, links, lists, tables, cards, and empty states used by the app.
- Use strong spacing, hierarchy, alignment, colors, borders, shadows, hover/focus states, and responsive CSS.
- CSS should be complete enough for a polished preview: include layout, component, interaction, and mobile rules.
- Avoid old tutorial UI: #333 headers, #4CAF50 buttons, 0 0 10px shadows, plain centered cards.
- No text collisions. Use grid/flex gaps for repeated rows and cards.

REQUEST-SPECIFIC GUIDANCE:
{app_guidance}

SELF-CHECK:
- The preview matches the requested app type.
- Interactive-looking controls are connected to state.
- CSS includes @media responsive rules.
- JSON strings are escaped correctly.
"""


def build_app_guidance(user_prompt: str) -> str:

    prompt = user_prompt.lower()
    rules = []

    guidance_by_keyword = [
        (
            ("todo", "task", "kanban", "planner"),
            "For productivity/task apps, include useful task data and make add, remove, complete, filter, or status controls update state."
        ),
        (
            ("calculator", "converter"),
            "For calculator/converter apps, include a working display, keypad or inputs, clear/reset behavior, and computed results."
        ),
        (
            ("dashboard", "analytics", "admin", "crm"),
            "For dashboards, include metrics, data cards, filters, tables or chart-like CSS visuals, and realistic operational content."
        ),
        (
            ("saas", "landing", "pricing", "startup"),
            "For marketing or SaaS pages, include hero, value proposition, feature sections, trust signals, pricing or CTA, and avoid unrelated app widgets."
        ),
        (
            ("ecommerce", "shop", "store", "product"),
            "For commerce apps, include product cards, cart or selection state, prices, filters, and clear purchase actions."
        ),
        (
            ("portfolio", "resume", "personal site"),
            "For portfolio sites, include profile, projects, skills, proof points, contact CTA, and a visual identity suited to the person."
        ),
        (
            ("chat", "message", "support"),
            "For chat/support apps, include conversation layout, message composer, sample messages, and visible send or status behavior."
        ),
        (
            ("booking", "calendar", "appointment", "schedule"),
            "For booking/calendar apps, include date/time choices, availability, selected state, and confirmation-style details."
        ),
        (
            ("game", "quiz", "trivia"),
            "For games or quizzes, include score/progress state, clear choices or controls, feedback, and restart behavior."
        ),
    ]

    for keywords, guidance in guidance_by_keyword:

        if any(keyword in prompt for keyword in keywords):

            rules.append(f"- {guidance}")

    if not rules:

        rules.append(
            "- Infer the app category from the request and build only that product experience. Keep the concept focused and avoid adding unrelated todo, SaaS, dashboard, calculator, or ecommerce sections."
        )

    return "\n".join(
        rules
    )
