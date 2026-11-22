import os
import shutil
import subprocess
import sys


def main() -> int:
    project_dir = os.path.dirname(os.path.abspath(__file__))
    app_py = os.path.join(project_dir, "app.py")
    dist_dir = os.path.join(project_dir, "dist")

    cmd = [
        sys.executable,
        "-m",
        "PyInstaller",
        "--noconfirm",
        "--clean",
        "--windowed",
        "--name",
        "PinterestDownloader",
        "--collect-all",
        "gallery_dl",
    ]

    is_mac = sys.platform == "darwin"
    is_win = sys.platform.startswith("win")

    if is_win:
        cmd.append("--onefile")

    cmd.append(app_py)

    print(f"[{sys.platform}] Executando PyInstaller:")
    print("$ " + " ".join(cmd))
    proc = subprocess.run(cmd, cwd=project_dir)
    if proc.returncode != 0:
        return proc.returncode

    if is_mac:
        app_path = os.path.join(dist_dir, "PinterestDownloader.app")
        if os.path.exists(app_path):
            zip_dest = os.path.join(dist_dir, "PinterestDownloader-macOS")
            print(f"Criando arquivo ZIP para macOS: {zip_dest}.zip")
            shutil.make_archive(zip_dest, "zip", dist_dir, "PinterestDownloader.app")
            print(f"Pronto: {zip_dest}.zip")

    print("\nBuild concluído com sucesso!")
    if is_win:
        print(f"Executável gerado: {os.path.join(dist_dir, 'PinterestDownloader.exe')}")
    elif is_mac:
        print(f"App gerado: {os.path.join(dist_dir, 'PinterestDownloader.app')}")
        print(f"Zip gerado: {os.path.join(dist_dir, 'PinterestDownloader-macOS.zip')}")
    else:
        print(f"Binário gerado em: {dist_dir}")

    return 0


if __name__ == "__main__":
    raise SystemExit(main())

