import subprocess
import shutil
import socket


def find_free_port():

    with socket.socket(
        socket.AF_INET,
        socket.SOCK_STREAM
    ) as sock:

        sock.bind(
            ("127.0.0.1", 0)
        )

        return sock.getsockname()[1]


def run_react_app(project_path):

    npm = shutil.which("npm")

    if npm is None:

        raise RuntimeError(
            "npm is not installed or not available in PATH."
        )

    port = find_free_port()

    # INSTALL PACKAGES
    subprocess.run(
        [npm, "install"],
        cwd=project_path,
        check=True
    )

    # RUN VITE SERVER
    subprocess.Popen(
        [
            npm,
            "run",
            "dev",
            "--",
            "--host",
            "127.0.0.1",
            "--port",
            str(port)
        ],
        cwd=project_path
    )

    return f"http://127.0.0.1:{port}"
