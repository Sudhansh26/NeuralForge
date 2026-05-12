from groq import AuthenticationError, BadRequestError, Groq, RateLimitError
from dotenv import load_dotenv

import os
import json
import re

BACKEND_DIR = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        ".."
    )
)

PROJECT_ROOT = os.path.abspath(
    os.path.join(
        BACKEND_DIR,
        ".."
    )
)

load_dotenv(
    os.path.join(PROJECT_ROOT, ".env")
)
load_dotenv(
    os.path.join(BACKEND_DIR, ".env")
)

# GROQ CLIENT
client = Groq(
    api_key=os.getenv(
        "GROQ_API_KEY"
    )
)

# SYSTEM PROMPT
SYSTEM_PROMPT = """
You are a senior React engineer and product designer.

Return ONLY valid JSON.

Return response in this format:

{
  "project_name": "Project Name",
  "files": [
    {
      "path": "src/App.jsx",
      "content": "React code"
    },
    {
      "path": "src/App.css",
      "content": "CSS code"
    }
  ]
}

Rules:
- Always include src/App.jsx
- Always include src/App.css
- App.jsx must import "./App.css"
- Use React and CSS only
- Build modern responsive UI
- Use clean layouts and spacing
- Make the app feel like a real product
- Keep all code self-contained
- Generated app must run in a Vite React app
- No markdown
- No explanation
- No triple backticks
"""


# MAIN GENERATION FUNCTION
def generate_response(prompt: str):

    current_prompt = prompt
    use_json_mode = os.getenv(
        "GROQ_JSON_MODE",
        "false"
    ).lower() == "true"
    max_attempts = int(
        os.getenv(
            "GROQ_JSON_RETRIES",
            "0"
        )
    ) + 1

    if use_json_mode:

        max_attempts += 1

    for attempt in range(max_attempts):

        content = ""

        try:

            print(f"LLM CALL STARTED ({attempt + 1}/{max_attempts})")

            request_payload = {
                "model": "llama-3.3-70b-versatile",
                "messages": [
                    {
                        "role": "system",
                        "content": SYSTEM_PROMPT
                    },
                    {
                        "role": "user",
                        "content": current_prompt
                    }
                ],
                "temperature": 0.3,
                "max_completion_tokens": 8192
            }

            if use_json_mode:

                request_payload["response_format"] = {
                    "type": "json_object"
                }

            response = client.chat.completions.create(
                **request_payload
            )

            content = response.choices[
                0
            ].message.content

            print("RAW MODEL OUTPUT:")
            print(content)

            content = extract_json_content(
                content
            )

            parsed_json = json.loads(
                content
            )

            return parsed_json

        except RateLimitError as e:

            print(f"Groq rate limit error: {e}")

            raise RuntimeError(
                "Groq rate limit reached. Please wait a few minutes and try again."
            ) from e

        except AuthenticationError as e:

            print(f"Groq authentication error: {e}")

            raise RuntimeError(
                "Groq API key is invalid. Create a fresh Groq API key and update backend/.env."
            ) from e

        except BadRequestError as e:

            message = str(e)

            if use_json_mode and "json_validate_failed" in message:

                print("Groq JSON mode failed. Retrying without response_format.")
                use_json_mode = False
                current_prompt = prompt
                continue

            raise RuntimeError(
                f"Groq request failed: {message}"
            ) from e

        except json.JSONDecodeError as e:

            print(f"JSON decode error on attempt {attempt + 1}")
            print(content)

            # LAST ATTEMPT FAILED
            if attempt == max_attempts - 1:

                raise RuntimeError(
                    "Model returned invalid JSON."
                ) from e

            # RETRY PROMPT
            current_prompt = f"""
            Previous response was invalid JSON.

            Return ONLY valid JSON.

            Rules:
            - No markdown
            - No explanation
            - No triple backticks

            Original request:
            {prompt}
            """

            continue


# JSON CLEANER
def extract_json_content(content: str):

    content = content.strip()

    # REMOVE MARKDOWN BLOCKS
    if content.startswith("```"):

        content = re.sub(
            r"^```(?:json)?\s*",
            "",
            content
        )

        content = re.sub(
            r"\s*```$",
            "",
            content
        )

    # FIND JSON OBJECT
    start = content.find("{")
    end = content.rfind("}")

    if start != -1 and end != -1:

        return content[
            start:end + 1
        ]

    return content
