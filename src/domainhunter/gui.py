from __future__ import annotations

import queue
import threading
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk
from typing import Callable

from . import __version__
from .gui_support import COMMON_TLDS, format_summary, merge_tlds, result_values
from .hunter import DomainHunter, normalize_names
from .input import parse_names
from .models import DomainResult, Status


class DomainHunterApp:
    """Small desktop interface around DomainHunter's existing checker."""

    def __init__(
        self,
        root: tk.Tk,
        hunter_factory: Callable[[], DomainHunter] = DomainHunter,
    ) -> None:
        self.root = root
        self.hunter_factory = hunter_factory
        self.events: queue.Queue[tuple[str, object]] = queue.Queue()
        self.running = False
        self.completed = 0
        self.total = 0
        self.counts = {status: 0 for status in Status}
        self.tld_vars: dict[str, tk.BooleanVar] = {}

        root.title(f"DomainHunter {__version__}")
        root.geometry("1080x700")
        root.minsize(820, 560)
        root.columnconfigure(0, weight=1)
        root.rowconfigure(0, weight=1)

        self._build_ui()

    def _build_ui(self) -> None:
        container = ttk.Frame(self.root, padding=12)
        container.grid(row=0, column=0, sticky="nsew")
        container.columnconfigure(0, weight=1)
        container.rowconfigure(3, weight=1)

        input_frame = ttk.LabelFrame(
            container,
            text="Nombres de dominio (sin extensión)",
            padding=10,
        )
        input_frame.grid(row=0, column=0, sticky="nsew")
        input_frame.columnconfigure(0, weight=1)
        input_frame.rowconfigure(1, weight=1)

        controls = ttk.Frame(input_frame)
        controls.grid(row=0, column=0, sticky="ew", pady=(0, 8))
        controls.columnconfigure(1, weight=1)

        ttk.Button(
            controls,
            text="Elegir archivo…",
            command=self._choose_file,
        ).grid(row=0, column=0, sticky="w")

        self.file_label = ttk.Label(controls, text="O pega los nombres debajo")
        self.file_label.grid(row=0, column=1, sticky="w", padx=(10, 0))

        self.names_text = tk.Text(input_frame, height=7, wrap="word", undo=True)
        self.names_text.grid(row=1, column=0, sticky="nsew")

        tld_frame = ttk.LabelFrame(container, text="Extensiones", padding=10)
        tld_frame.grid(row=1, column=0, sticky="ew", pady=(10, 0))
        tld_frame.columnconfigure(len(COMMON_TLDS) + 1, weight=1)

        for column, tld in enumerate(COMMON_TLDS):
            variable = tk.BooleanVar(value=True)
            self.tld_vars[tld] = variable
            ttk.Checkbutton(
                tld_frame,
                text=f".{tld}",
                variable=variable,
            ).grid(row=0, column=column, sticky="w", padx=(0, 12))

        ttk.Label(tld_frame, text="Otras:").grid(
            row=0,
            column=len(COMMON_TLDS),
            sticky="e",
            padx=(8, 5),
        )
        self.custom_tlds = ttk.Entry(tld_frame)
        self.custom_tlds.grid(
            row=0,
            column=len(COMMON_TLDS) + 1,
            sticky="ew",
        )
        self.custom_tlds.insert(0, "")

        action_frame = ttk.Frame(container)
        action_frame.grid(row=2, column=0, sticky="ew", pady=10)
        action_frame.columnconfigure(1, weight=1)

        self.check_button = ttk.Button(
            action_frame,
            text="Comprobar",
            command=self._start_check,
        )
        self.check_button.grid(row=0, column=0, sticky="w")

        self.progress = ttk.Progressbar(action_frame, mode="determinate")
        self.progress.grid(row=0, column=1, sticky="ew", padx=(10, 0))

        result_frame = ttk.LabelFrame(container, text="Resultados", padding=8)
        result_frame.grid(row=3, column=0, sticky="nsew")
        result_frame.columnconfigure(0, weight=1)
        result_frame.rowconfigure(0, weight=1)

        columns = (
            "domain",
            "status",
            "source",
            "registered",
            "expires",
            "registrar",
            "error",
        )
        self.results = ttk.Treeview(
            result_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )
        headings = {
            "domain": "Dominio",
            "status": "Estado",
            "source": "Fuente",
            "registered": "Alta",
            "expires": "Caducidad",
            "registrar": "Registrador",
            "error": "Detalle",
        }
        widths = {
            "domain": 180,
            "status": 90,
            "source": 110,
            "registered": 95,
            "expires": 95,
            "registrar": 180,
            "error": 220,
        }
        for column in columns:
            self.results.heading(column, text=headings[column])
            self.results.column(
                column,
                width=widths[column],
                minwidth=70,
                stretch=column in {"domain", "registrar", "error"},
            )

        self.results.tag_configure(Status.FREE.value, foreground="#147a2e")
        self.results.tag_configure(Status.TAKEN.value, foreground="#a11b1b")
        self.results.tag_configure(Status.UNKNOWN.value, foreground="#8a6500")
        self.results.grid(row=0, column=0, sticky="nsew")

        scrollbar = ttk.Scrollbar(
            result_frame,
            orient="vertical",
            command=self.results.yview,
        )
        scrollbar.grid(row=0, column=1, sticky="ns")
        self.results.configure(yscrollcommand=scrollbar.set)

        self.summary = ttk.Label(container, text="Listo")
        self.summary.grid(row=4, column=0, sticky="w", pady=(8, 0))

    def _choose_file(self) -> None:
        filename = filedialog.askopenfilename(
            title="Seleccionar lista de dominios",
            filetypes=(("Archivos de texto", "*.txt"), ("Todos", "*.*")),
        )
        if not filename:
            return

        try:
            text = Path(filename).read_text(encoding="utf-8-sig")
        except (OSError, UnicodeError) as error:
            messagebox.showerror("No se pudo abrir el archivo", str(error))
            return

        self.names_text.delete("1.0", tk.END)
        self.names_text.insert("1.0", text)
        self.file_label.configure(text=filename)

    def _start_check(self) -> None:
        if self.running:
            return

        names = normalize_names(parse_names(self.names_text.get("1.0", tk.END)))
        selected = [
            tld for tld, variable in self.tld_vars.items() if variable.get()
        ]
        tlds = merge_tlds(selected, self.custom_tlds.get())

        if not names:
            messagebox.showwarning(
                "Faltan dominios",
                "Pega al menos un nombre o selecciona un archivo.",
            )
            return
        if not tlds:
            messagebox.showwarning(
                "Faltan extensiones",
                "Selecciona o escribe al menos una extensión.",
            )
            return

        for item in self.results.get_children():
            self.results.delete(item)

        self.running = True
        self.completed = 0
        self.total = len(names) * len(tlds)
        self.counts = {status: 0 for status in Status}
        self.check_button.configure(state=tk.DISABLED)
        self.progress.configure(maximum=self.total, value=0)
        self.summary.configure(
            text=format_summary(0, self.total, self.counts),
        )

        worker = threading.Thread(
            target=self._run_checks,
            args=(names, tlds),
            daemon=True,
        )
        worker.start()
        self.root.after(80, self._drain_events)

    def _run_checks(self, names: list[str], tlds: list[str]) -> None:
        try:
            hunter = self.hunter_factory()
            for result in hunter.iter_results(names, tlds):
                self.events.put(("result", result))
        except Exception as error:
            self.events.put(("error", str(error)))
        finally:
            self.events.put(("done", None))

    def _drain_events(self) -> None:
        finished = False

        while True:
            try:
                event, payload = self.events.get_nowait()
            except queue.Empty:
                break

            if event == "result" and isinstance(payload, DomainResult):
                self._add_result(payload)
            elif event == "error":
                messagebox.showerror("La comprobación se interrumpió", str(payload))
            elif event == "done":
                finished = True

        if finished:
            self.running = False
            self.check_button.configure(state=tk.NORMAL)
            self.summary.configure(
                text=format_summary(self.completed, self.total, self.counts),
            )
            return

        self.root.after(80, self._drain_events)

    def _add_result(self, result: DomainResult) -> None:
        self.results.insert(
            "",
            tk.END,
            values=result_values(result),
            tags=(result.status.value,),
        )
        self.completed += 1
        self.counts[result.status] += 1
        self.progress.configure(value=self.completed)
        self.summary.configure(
            text=format_summary(self.completed, self.total, self.counts),
        )


def main() -> None:
    root = tk.Tk()
    DomainHunterApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
