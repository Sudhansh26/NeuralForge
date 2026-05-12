import os
import json
import re


PROJECT_ROOT = os.path.abspath(
    os.path.join(
        os.path.dirname(__file__),
        "..",
        ".."
    )
)


def safe_project_name(name):

    name = name.strip().lower()
    name = re.sub(r"[^a-z0-9_-]+", "_", name)
    name = re.sub(r"_+", "_", name).strip("_")

    return name or "generated_app"


def create_vite_template(base_path, project_name):

    os.makedirs(
        os.path.join(base_path, "src"),
        exist_ok=True
    )

    package_json = {
        "name": project_name,
        "private": True,
        "version": "0.0.0",
        "type": "module",
        "scripts": {
            "dev": "vite",
            "build": "vite build",
            "preview": "vite preview"
        },
        "dependencies": {
            "@vitejs/plugin-react": "^6.0.1",
            "vite": "^8.0.12",
            "react": "^19.2.6",
            "react-dom": "^19.2.6"
        },
        "devDependencies": {}
    }

    with open(
        os.path.join(base_path, "package.json"),
        "w",
        encoding="utf-8"
    ) as f:

        json.dump(
            package_json,
            f,
            indent=2
        )

    with open(
        os.path.join(base_path, "index.html"),
        "w",
        encoding="utf-8"
    ) as f:

        f.write(
            '<!doctype html>\n'
            '<html lang="en">\n'
            '  <head>\n'
            '    <meta charset="UTF-8" />\n'
            '    <meta name="viewport" content="width=device-width, initial-scale=1.0" />\n'
            '    <title>Generated App</title>\n'
            '  </head>\n'
            '  <body>\n'
            '    <div id="root"></div>\n'
            '    <script type="module" src="/src/main.jsx"></script>\n'
            '  </body>\n'
            '</html>\n'
        )

    main_path = os.path.join(
        base_path,
        "src",
        "main.jsx"
    )

    if not os.path.exists(main_path):

        with open(
            main_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                "import React from 'react'\n"
                "import { createRoot } from 'react-dom/client'\n"
                "import App from './App.jsx'\n\n"
                "createRoot(document.getElementById('root')).render(\n"
                "  <React.StrictMode>\n"
                "    <App />\n"
                "  </React.StrictMode>,\n"
                ")\n"
            )

    app_path = os.path.join(
        base_path,
        "src",
        "App.jsx"
    )

    if not os.path.exists(app_path):

        with open(
            app_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(
                "function App() {\n"
                "  return <h1>Generated App</h1>\n"
                "}\n\n"
                "export default App\n"
            )


def save_project(project_data):

    project_name = safe_project_name(
        project_data["project_name"]
    )

    base_path = os.path.join(
        PROJECT_ROOT,
        "generated_apps",
        project_name
    )

    # CREATE MINIMAL VITE PROJECT
    create_vite_template(
        base_path,
        project_name
    )

    # WRITE GENERATED FILES
    for file in project_data["files"]:

        file_path = os.path.join(
            base_path,
            file["path"]
        )

        os.makedirs(
            os.path.dirname(file_path),
            exist_ok=True
        )

        with open(
            file_path,
            "w",
            encoding="utf-8"
        ) as f:

            f.write(file["content"])

    return base_path
