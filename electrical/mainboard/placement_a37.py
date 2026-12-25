"""A37 local USB/EC support -- actual DNP placement only."""
from pathlib import Path
import json
from placement_a35 import apply as apply_parts
H=Path(__file__).resolve().parent
def apply(board,items):
    return apply_parts(board,items,json.loads((H/'a37-placement-parts.json').read_text()))
