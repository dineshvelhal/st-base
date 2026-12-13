import sys
from pathlib import Path

# Make `lib` and `app_pages` importable when running pytest from any folder.
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
