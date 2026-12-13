"""Application-wide settings. Change these first when starting a new project from this baseline."""
import os
from pathlib import Path

APP_NAME = "Streamlit Base"
APP_VERSION = "0.1.0"
APP_DESCRIPTION = "A baseline for new Streamlit apps."  # shown under About in the top-right menu
APP_AUTHOR = "Dinesh Velhal"  # shown under About in the top-right menu
APP_AUTHOR_URL = "https://www.linkedin.com/in/dineshvelhal/"  # e.g. a LinkedIn profile; links the author name in the footer. Empty = no link

# Logo shown with st.logo: full logo in the open sidebar, icon when the sidebar is collapsed.
LOGO_IMAGE = "images/logo.svg"
LOGO_ICON_IMAGE = "images/logo_icon.svg"
# Height of the logo: "small" (20px), "medium" (24px), "large" (32px) or pixels. Streamlit caps a pixel
# height at about the header height (~48px with this theme's 15px base font), so stay at or below that.
LOGO_SIZE = 44
LOGO_ICON_SIZE = "large"  # icon shown when the sidebar is collapsed

# Browser tab icon: an image path, an emoji, or ":material/icon_name:".
APP_ICON = LOGO_ICON_IMAGE

# Folder for application data files (JSON stores etc.)
WORKSPACE = Path("workspace")

# Local user store. Defaults to the Streamlit secrets file (git-ignored).
# Override with the APP_USERS_FILE environment variable (used by the tests).
USERS_FILE = Path(os.environ.get("APP_USERS_FILE", ".streamlit/secrets.toml"))

LOG_LEVEL = "INFO"
LOG_FORMAT = "[%(asctime)s][%(levelname)s][%(name)-20s:%(lineno)4d] %(message)s"
