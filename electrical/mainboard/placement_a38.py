"""A38 physically local TPS62867 right-side supply candidates; no networks/routes."""
from pathlib import Path
import json
from placement_a35 import apply as apply_parts
H=Path(__file__).resolve().parent
def apply(board,items):
    return apply_parts(board,items,json.loads((H/'a38-placement-parts.json').read_text()))
