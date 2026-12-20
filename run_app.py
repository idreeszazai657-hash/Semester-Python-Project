
import os
import sys
from pathlib import Path

from streamlit.web import cli as stcli


if getattr(sys, "frozen", False):
    # Location of the packaged application.
    project_path = Path(sys._MEIPASS)
    executable_folder = Path(sys.executable).resolve().parent

    # Use the Chromium browsers packaged beside the EXE.
    browser_folder = executable_folder / "ms-playwright"
    os.environ["PLAYWRIGHT_BROWSERS_PATH"] = str(browser_folder)

    sys.path.insert(0, str(project_path))

    app_path = (
        project_path
        / "fake_news_detector"
        / "streamlit_app.py"
    )

else:
    # Running directly from the source project.
    project_path = Path(__file__).resolve().parent

    app_path = (
        project_path
        / "src"
        / "fake_news_detector"
        / "streamlit_app.py"
    )


if not app_path.exists():
    raise FileNotFoundError(
        f"Streamlit application not found: {app_path}"
    )


sys.argv = [
    "streamlit",
    "run",
    str(app_path),
    "--server.headless=true",
    "--global.developmentMode=false",
]


if __name__ == "__main__":
    sys.exit(stcli.main())
