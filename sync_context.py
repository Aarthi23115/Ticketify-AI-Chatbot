"""
Refresh the bundled Ticketify snapshot in context/ from a Ticketify checkout.

Usage:
    python sync_context.py path/to/Ticketify-

The path is the root of the Ticketify repository (the folder that contains
README.md and the Ticketify/ Django project). Run this whenever Ticketify's
code changes, then run build_index.py and commit context/ and
ticketify_faiss_index/.
"""
import shutil
import sys
from pathlib import Path

# Files the chatbot uses (key -> path inside the Ticketify Django project)
CONTEXT_FILES = {
    "readme": "README.md",
    "models": "events/models.py",
    "views": "events/views.py",
    "api_views": "events/api_views.py",
    "qr_service": "events/services/qr_service.py",
}

DEST = Path(__file__).resolve().parent / "context"


def main():
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    repo_root = Path(sys.argv[1]).expanduser().resolve()
    project = repo_root / "Ticketify"
    if not (project / "events" / "models.py").exists():
        sys.exit(f"Could not find Ticketify/events/models.py under {repo_root}")

    for key, relative in CONTEXT_FILES.items():
        # Prefer the repository README (the up-to-date one) for the readme entry.
        source = repo_root / "README.md" if key == "readme" else project / relative
        target = DEST / relative
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copyfile(source, target)
        print(f"copied {source.relative_to(repo_root)} -> context/{relative}")


if __name__ == "__main__":
    main()
