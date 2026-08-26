"""
build_exe.py — Helper script to invoke PyInstaller using tukdify.spec.

Run:  python build_exe.py
"""

import sys
import PyInstaller.__main__

if __name__ == "__main__":
    print("Building Tukdify MultiCompressor standalone executable...")
    PyInstaller.__main__.run(["tukdify.spec", "--noconfirm", "--clean"])
    print("\nBuild complete. Check dist/Tukdify-MultiCompressor.exe")
