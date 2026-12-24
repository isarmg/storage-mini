"""Regenerate current A23 actual CAD overlay; no historical A6 geometry."""
import runpy,shutil
from pathlib import Path
P=Path(__file__).resolve().parent
runpy.run_path(str(P/'fpc/render_a23_overlay.py'),run_name='__main__')
shutil.copyfile(P/'fpc/A23-same-layer-overlay.png',P/'layout.png')
