"""Start the API and dashboard together for local development."""

from __future__ import annotations

import signal
import subprocess
import sys


def main() -> None:
    """Run FastAPI and Streamlit, stopping both processes on Ctrl+C."""
    commands = [
        [sys.executable, "-m", "uvicorn", "app:app", "--host", "127.0.0.1", "--port", "8000"],
        [sys.executable, "-m", "streamlit", "run", "streamlit_app.py", "--server.headless", "true"],
    ]
    processes = [subprocess.Popen(command) for command in commands]
    try:
        processes[0].wait()
    except KeyboardInterrupt:
        pass
    finally:
        for process in processes:
            if process.poll() is None:
                process.send_signal(signal.SIGTERM)


if __name__ == "__main__":
    main()
