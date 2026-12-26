"""Current A39 placement-only native verification entry point."""
from pathlib import Path
import runpy
if __name__=="__main__":
    runpy.run_path(str(Path(__file__).with_name("verify_a39_layout.py")),run_name="__main__")
