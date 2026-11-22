import os
import queue
import shutil
import subprocess
import sys
import threading
import tkinter as tk
from importlib.util import find_spec
from tkinter import filedialog, messagebox, ttk


def _gallery_dl_cmd() -> list[str] | None:
    """
    Retorna o comando para executar o gallery-dl:
    - Se estiver empacotado (frozen), usa o próprio executável com flag interna
    - Prefere o executável `gallery-dl` se estiver no PATH
    - Caso contrário, usa `python -m gallery_dl` se o módulo estiver instalado
    """
    if getattr(sys, "frozen", False):
        return [sys.executable, "--gallery-dl-internal"]
    if shutil.which("gallery-dl"):
        return ["gallery-dl"]
    if find_spec("gallery_dl") is not None:
        return [sys.executable, "-m", "gallery_dl"]
    return None


def _is_gallery_dl_available() -> bool:
    if getattr(sys, "frozen", False):
        return True
    return _gallery_dl_cmd() is not None


def _ensure_gallery_dl_installed(log_queue: "queue.Queue[str]") -> bool:
    """
    Tenta instalar gallery-dl via pip no Python atual (caso rodando em modo script).
    Retorna True se instalado/disponível após tentativa.
    """
    if getattr(sys, "frozen", False):
        return True
    if _is_gallery_dl_available():
        return True

    log_queue.put("Instalando gallery-dl via pip…\n")
    cmd = [sys.executable, "-m", "pip", "install", "-U", "gallery-dl"]
    log_queue.put(f"$ {' '.join(cmd)}\n")

    proc = subprocess.Popen(
        cmd,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    assert proc.stdout is not None
    for line in proc.stdout:
        log_queue.put(line)
    code = proc.wait()

    if code != 0:
        log_queue.put(f"Falha ao instalar gallery-dl (exit code = {code}).\n")
        return False

    return _is_gallery_dl_available()


def _looks_like_url(value: str) -> bool:
    value = (value or "").strip()
    if not value:
        return False
    if any(ch.isspace() for ch in value):
        return False
    return value.startswith("http://") or value.startswith("https://")


def _looks_like_pinterest_url(value: str) -> bool:
    value = (value or "").strip().lower()
    return _looks_like_url(value) and "pinterest." in value


def _download_with_gallery_dl(url: str, output_dir: str, log_queue: "queue.Queue[str]") -> int:
    """
    Usa gallery-dl para baixar um board/pasta do Pinterest.
    Retorna o code (0 = sucesso).
    """
    os.makedirs(output_dir, exist_ok=True)

    # Template simples: salva tudo direto dentro da pasta escolhida, com o nome original.
    # gallery-dl expande {filename} / {extension}. Alguns extratores podem usar outros campos;
    # isso é suficiente para a maioria dos casos.
    filename_template = os.path.join(output_dir, "{filename}.{extension}")

    base_cmd = _gallery_dl_cmd()
    if base_cmd is None:
        log_queue.put(
            "Erro: gallery-dl não está disponível.\n"
            "Instale com: python -m pip install -U gallery-dl\n"
        )
        return 127

    cmd = base_cmd + ["--dest", output_dir, "-o", f"filename={filename_template}", url]

    log_queue.put(f"$ {' '.join(cmd)}\n")

    popen_kwargs = {}
    if sys.platform == "win32":
        popen_kwargs["creationflags"] = getattr(subprocess, "CREATE_NO_WINDOW", 0x08000000)

    try:
        proc = subprocess.Popen(
            cmd,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,
            text=True,
            bufsize=1,
            **popen_kwargs,
        )
    except FileNotFoundError:
        log_queue.put(
            "Erro: não foi possível executar o gallery-dl.\n"
            "Se necessário, instale com: python -m pip install -U gallery-dl\n"
        )
        return 127

    assert proc.stdout is not None
    for line in proc.stdout:
        log_queue.put(line)

    return proc.wait()


class App(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Pinterest Downloader (boards/pastas)")
        self.geometry("820x520")

        self.log_queue: "queue.Queue[str]" = queue.Queue()
        self.worker_thread: threading.Thread | None = None

        self.url_var = tk.StringVar()
        default_dir = os.path.join(os.path.expanduser("~"), "Downloads")
        if not os.path.isdir(default_dir):
            default_dir = os.path.abspath(os.getcwd())
        self.dir_var = tk.StringVar(value=default_dir)

        self._build_ui()
        self._poll_logs()

    def _build_ui(self) -> None:
        frm = ttk.Frame(self, padding=12)
        frm.pack(fill=tk.BOTH, expand=True)

        ttk.Label(frm, text="Link do Pinterest (board/pasta):").grid(row=0, column=0, sticky="w")
        url_entry = ttk.Entry(frm, textvariable=self.url_var)
        url_entry.grid(row=1, column=0, columnspan=2, sticky="ew", pady=(4, 10))

        ttk.Label(frm, text="Pasta de destino:").grid(row=2, column=0, sticky="w")
        dir_entry = ttk.Entry(frm, textvariable=self.dir_var)
        dir_entry.grid(row=3, column=0, sticky="ew", pady=(4, 10))

        ttk.Button(frm, text="Escolher…", command=self._choose_dir).grid(row=3, column=1, sticky="ew", padx=(8, 0))

        self.start_btn = ttk.Button(frm, text="Baixar imagens", command=self._start_download)
        self.start_btn.grid(row=4, column=0, sticky="w")

        self.status_var = tk.StringVar(value="")
        ttk.Label(frm, textvariable=self.status_var).grid(row=4, column=0, sticky="e")

        ttk.Separator(frm).grid(row=5, column=0, columnspan=2, sticky="ew", pady=10)

        ttk.Label(frm, text="Log:").grid(row=6, column=0, sticky="w")
        self.log_text = tk.Text(frm, height=18, wrap="word")
        self.log_text.grid(row=7, column=0, columnspan=2, sticky="nsew")

        scrollbar = ttk.Scrollbar(frm, orient="vertical", command=self.log_text.yview)
        scrollbar.grid(row=7, column=2, sticky="ns")
        self.log_text.configure(yscrollcommand=scrollbar.set)

        frm.columnconfigure(0, weight=1)
        frm.rowconfigure(7, weight=1)

        if not _is_gallery_dl_available():
            self._append_log(
                "Aviso: `gallery-dl` não está disponível (nem no PATH, nem como módulo Python).\n"
                "Instale com: python -m pip install -U gallery-dl\n\n"
            )

    def _choose_dir(self) -> None:
        chosen = filedialog.askdirectory(title="Escolha a pasta de destino")
        if chosen:
            self.dir_var.set(chosen)

    def _start_download(self) -> None:
        if self.worker_thread and self.worker_thread.is_alive():
            messagebox.showinfo("Download em andamento", "Já existe um download em andamento.")
            return

        url = (self.url_var.get() or "").strip()
        output_dir = (self.dir_var.get() or "").strip()

        if not url:
            messagebox.showerror("Campo obrigatório", "Cole um link do Pinterest.")
            return
        if not _looks_like_url(url):
            messagebox.showerror(
                "Link inválido",
                "O campo de link precisa conter uma URL (começando com http:// ou https://) e sem espaços/quebras de linha.",
            )
            return
        if not _looks_like_pinterest_url(url):
            ok = messagebox.askyesno(
                "Link não parece do Pinterest",
                "O link não parece ser do Pinterest.\n\nDeseja tentar mesmo assim?",
            )
            if not ok:
                return
        if not output_dir:
            messagebox.showerror("Campo obrigatório", "Escolha uma pasta de destino.")
            return

        if not _is_gallery_dl_available():
            ok = messagebox.askyesno(
                "Dependência não encontrada",
                "gallery-dl não está instalado ou não foi encontrado.\n\n"
                "Deseja instalar agora via pip (python -m pip install -U gallery-dl)?",
            )
            if not ok:
                return

        self.start_btn.configure(state="disabled")
        self.status_var.set("Baixando…")
        self._append_log(f"Iniciando download de:\n{url}\n\nDestino:\n{output_dir}\n\n")

        def run() -> None:
            if not _ensure_gallery_dl_installed(self.log_queue):
                self.log_queue.put("\nFinalizado (exit code = 127).\n")
                self.log_queue.put("__DONE__")
                return
            code = _download_with_gallery_dl(url, output_dir, self.log_queue)
            self.log_queue.put(f"\nFinalizado (exit code = {code}).\n")
            self.log_queue.put("__DONE__")

        self.worker_thread = threading.Thread(target=run, daemon=True)
        self.worker_thread.start()

    def _append_log(self, text: str) -> None:
        self.log_text.insert("end", text)
        self.log_text.see("end")

    def _poll_logs(self) -> None:
        try:
            while True:
                msg = self.log_queue.get_nowait()
                if msg == "__DONE__":
                    self.start_btn.configure(state="normal")
                    self.status_var.set("Pronto")
                    continue
                self._append_log(msg)
        except queue.Empty:
            pass
        self.after(100, self._poll_logs)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] == "--gallery-dl-internal":
        try:
            import gallery_dl
            sys.argv = ["gallery-dl"] + sys.argv[2:]
            sys.exit(gallery_dl.main())
        except Exception as exc:
            print(f"Erro ao executar gallery-dl embutido: {exc}", file=sys.stderr)
            sys.exit(1)
    App().mainloop()
