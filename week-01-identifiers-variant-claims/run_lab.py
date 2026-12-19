"""Run Weekly lab 1 from the week folder:  python run_lab.py"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from lab01.run_lab import main  # noqa: E402

if __name__ == "__main__":
    main()
