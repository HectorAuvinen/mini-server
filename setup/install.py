from pathlib import Path
import subprocess
import sys

if not Path("secrets.py").exists():
    print("Missing secrets.py")
    print("Run:")
    print("    cp secrets.example.py secrets.py")
    sys.exit(1)

subprocess.check_call(["make", "upload"])
subprocess.check_call(["make", "run"])
