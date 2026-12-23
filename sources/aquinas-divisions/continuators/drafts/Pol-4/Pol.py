import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import lib, b6
try:
    import b7
except ModuleNotFoundError: pass
lib.save()
