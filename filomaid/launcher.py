"""Launcher desktop do FILO MAID: servidor local + janela de controle.

Uso normal (executavel Windows): duplo clique -> janela com URL, servidor em
thread e navegador padrao aberto automaticamente.

Tambem pode ser usado em desenvolvimento:

    python -m filomaid.launcher
    python -m filomaid.launcher --no-browser --port 0
    python -m filomaid.launcher --no-gui --no-browser --port 8765
"""
from __future__ import annotations

import argparse
import os
import sys
import threading
import webbrowser
from pathlib import Path

from .version import RELEASE_LABEL, VERSION
from .webapp import build_server


def _is_frozen() -> bool:
    return bool(getattr(sys, "frozen", False))


def _data_dir() -> Path | None:
    if _is_frozen():
        base = Path(sys.executable).resolve().parent
    else:
        base = Path(__file__).resolve().parent.parent
    candidate = base / "dados"
    if candidate.is_dir():
        return candidate
    return None


def _start_server(
    host: str,
    port: int,
) -> tuple[object, threading.Thread, str]:
    server = build_server(host, port)
    actual_port = int(server.server_address[1])
    started = threading.Event()

    def run() -> None:
        started.set()
        try:
            server.serve_forever(poll_interval=0.2)
        except Exception:
            pass

    thread = threading.Thread(target=run, name="filomaid-web", daemon=True)
    thread.start()
    started.wait(timeout=5.0)
    display_host = "127.0.0.1" if host in ("0.0.0.0", "::", "") else host
    return server, thread, f"http://{display_host}:{actual_port}"


def _shutdown(server) -> None:
    try:
        server.shutdown()
    except Exception:
        pass
    try:
        server.server_close()
    except Exception:
        pass


def _open_browser(url: str) -> None:
    try:
        webbrowser.open(url, new=2)
    except Exception:
        pass


def _show_error(message: str) -> None:
    try:
        import tkinter as tk
        from tkinter import messagebox

        root = tk.Tk()
        root.withdraw()
        messagebox.showerror("FILO MAID", message)
        root.destroy()
    except Exception:
        # Em ambiente sem janela, tenta registrar em stderr se existir.
        try:
            if sys.stderr is not None:
                print(message, file=sys.stderr)
        except Exception:
            pass


def _run_gui(server, url: str, auto_open: bool) -> int:
    try:
        import tkinter as tk
        from tkinter import messagebox
    except Exception as exc:  # pragma: no cover - depende do ambiente desktop
        _show_error(f"Tkinter indisponivel: {exc}")
        return 1

    root = tk.Tk()
    root.title("FILO MAID")
    root.minsize(560, 260)
    root.geometry("640x280")
    root.protocol("WM_DELETE_WINDOW", lambda: None)
    closed = {"value": False}

    frame = tk.Frame(root, padx=20, pady=16)
    frame.pack(fill="both", expand=True)

    tk.Label(
        frame,
        text="FILO MAID",
        font=("Segoe UI", 20, "bold"),
        anchor="w",
    ).pack(fill="x")
    tk.Label(
        frame,
        text=(
            f"Servidor local ativo — {RELEASE_LABEL} ({VERSION}).\n"
            "A interface abre no navegador. Use o botão abaixo se ela não abrir."
        ),
        justify="left",
        anchor="w",
        wraplength=590,
    ).pack(fill="x", pady=(4, 12))

    url_var = tk.StringVar(value=url)
    url_entry = tk.Entry(
        frame,
        textvariable=url_var,
        state="readonly",
        readonlybackground="#f7f9fd",
        font=("Consolas", 11),
    )
    url_entry.pack(fill="x", ipady=6)

    status_var = tk.StringVar(value="Status: ativo em 127.0.0.1 (local)")
    tk.Label(
        frame,
        textvariable=status_var,
        fg="#147d64",
        anchor="w",
    ).pack(fill="x", pady=(8, 10))

    buttons = tk.Frame(frame)
    buttons.pack(fill="x")

    def open_browser() -> None:
        _open_browser(url_var.get())

    tk.Button(
        buttons,
        text="Abrir no navegador",
        command=open_browser,
        default="active",
        padx=12,
        pady=6,
    ).pack(side="left")

    def copy_url() -> None:
        try:
            root.clipboard_clear()
            root.clipboard_append(url_var.get())
            status_var.set("Link copiado para a área de transferência.")
        except Exception:
            status_var.set("Não foi possível copiar o link.")

    tk.Button(
        buttons,
        text="Copiar link",
        command=copy_url,
        padx=12,
        pady=6,
    ).pack(side="left", padx=(8, 0))

    data_dir = _data_dir()
    if data_dir is not None:
        def open_data() -> None:
            try:
                if hasattr(os, "startfile"):
                    os.startfile(str(data_dir))  # type: ignore[attr-defined]
            except Exception:
                messagebox.showerror("FILO MAID", f"Não foi possível abrir: {data_dir}")

        tk.Button(
            buttons,
            text="Abrir pasta de dados",
            command=open_data,
            padx=12,
            pady=6,
        ).pack(side="left", padx=(8, 0))

    def close() -> None:
        if closed["value"]:
            return
        closed["value"] = True
        status_var.set("Encerrando…")
        _shutdown(server)
        try:
            root.destroy()
        except Exception:
            pass

    tk.Button(
        buttons,
        text="Encerrar",
        command=close,
        padx=12,
        pady=6,
    ).pack(side="right")

    root.protocol("WM_DELETE_WINDOW", close)
    if auto_open:
        root.after(450, open_browser)
    try:
        root.mainloop()
    finally:
        if not closed["value"]:
            _shutdown(server)
    return 0


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(
        prog="filomaid",
        description="Servidor web local do FILO MAID",
    )
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", type=int, default=0)
    parser.add_argument("--no-browser", action="store_true")
    parser.add_argument("--no-gui", action="store_true")
    args = parser.parse_args(argv)

    try:
        server, thread, url = _start_server(args.host, args.port)
    except Exception as exc:  # pragma: no cover - falha de bind/dados
        _show_error(f"Não foi possível iniciar o servidor local:\n{exc}")
        return 1

    auto_open = not args.no_browser
    if not args.no_gui:
        try:
            return _run_gui(server, url, auto_open)
        finally:
            _shutdown(server)
    if auto_open:
        _open_browser(url)
    try:
        thread.join()
    except KeyboardInterrupt:
        pass
    finally:
        _shutdown(server)
    return 0


if __name__ == "__main__":  # pragma: no cover
    raise SystemExit(main())
