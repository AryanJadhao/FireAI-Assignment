import subprocess
import sys
from pathlib import Path

if __name__ == "__main__":
    test_file = Path(__file__).parent / "tests" / "test_tax.py"
    sys.exit(subprocess.call([sys.executable, "-m", "unittest", str(test_file), "-v"]))
