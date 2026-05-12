from pathlib import Path

def find_repo_root():
    current_dir = Path(__file__).resolve()
    while current_dir != current_dir.parent:
        if (current_dir / '.git').exists():  # Check if .git exists in this directory
            return current_dir
        current_dir = current_dir.parent