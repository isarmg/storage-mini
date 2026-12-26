"""Current A40 native verification entry point."""
from pathlib import Path
import runpy
if __name__=="__main__":
    runpy.run_path(str(Path(__file__).with_name("verify_a40_layout.py")),run_name="__main__")
