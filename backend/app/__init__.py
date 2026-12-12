import sys
from pathlib import Path

if sys.platform == "win32":
    import ctypes

    # Load the project's C++ runtime before Chroma or another native module
    # can load an incompatible copy from Windows System32.
    _cpp_runtime = ctypes.WinDLL(str(Path(sys.prefix) / "msvcp140.dll"))
