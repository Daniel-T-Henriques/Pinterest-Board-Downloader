import os
import subprocess
import sys


def main() -> int:
    # No Windows, o `pyinstaller.exe` pode não estar no PATH (instalação --user).
    # Executar como módulo evita depender do PATH.

    project_dir = os.path.dirname(os.path.abspath(__file__))
    app_py = os.path.join(project_dir, "app.py")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--onefile",
        "--windowed",
        "--name",
        "PinterestDownloader",
        "--hidden-import",
        "gallery_dl",
        app_py,
    ]

    print("$ " + " ".join(cmd))
    proc = subprocess.run(cmd)
    return int(proc.returncode)


if __name__ == "__main__":
    raise SystemExit(main())
