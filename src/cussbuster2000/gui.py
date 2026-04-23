from __future__ import annotations

from pathlib import Path
import tkinter as tk
from tkinter import filedialog, messagebox, ttk

from .core import build_text_report, scan_file


class CussBusterApp:
    def __init__(self, root: tk.Tk) -> None:
        self.root = root
        self.root.title("Cuss Buster 2000")
        self.root.geometry("900x640")
        self.root.minsize(780, 560)

        self.selected_file: Path | None = None
        self.last_report = ""
        self.status = tk.StringVar(value="Choose a subtitle file to scan.")

        self._build_styles()
        self._build_layout()

    def _build_styles(self) -> None:
        style = ttk.Style()
        if "clam" in style.theme_names():
            style.theme_use("clam")
        self.root.configure(bg="#f2e7d7")
        style.configure("App.TFrame", background="#f2e7d7")
        style.configure("Card.TFrame", background="#fffaf1")
        style.configure("Title.TLabel", background="#f2e7d7", foreground="#1d120f", font=("Helvetica", 26, "bold"))
        style.configure("Body.TLabel", background="#f2e7d7", foreground="#70584c", font=("Helvetica", 11))
        style.configure("CardTitle.TLabel", background="#fffaf1", foreground="#1d120f", font=("Helvetica", 12, "bold"))
        style.configure("Accent.TButton", font=("Helvetica", 11, "bold"))

    def _build_layout(self) -> None:
        shell = ttk.Frame(self.root, padding=24, style="App.TFrame")
        shell.pack(fill="both", expand=True)

        header = ttk.Frame(shell, style="App.TFrame")
        header.pack(fill="x")
        ttk.Label(header, text="Cuss Buster 2000", style="Title.TLabel").pack(anchor="w")
        ttk.Label(
            header,
            text="Scan subtitle files and generate a masked report of flagged language.",
            style="Body.TLabel",
        ).pack(anchor="w", pady=(6, 18))

        top = ttk.Frame(shell, style="App.TFrame")
        top.pack(fill="x")

        file_card = ttk.Frame(top, padding=16, style="Card.TFrame")
        file_card.pack(side="left", fill="both", expand=True)
        ttk.Label(file_card, text="Input File", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(file_card, text="Select one .srt or .vtt file.", style="Body.TLabel").pack(anchor="w", pady=(4, 10))
        self.file_label = ttk.Label(file_card, text="No file selected.", style="Body.TLabel")
        self.file_label.pack(anchor="w", pady=(0, 12))

        button_row = ttk.Frame(file_card, style="Card.TFrame")
        button_row.pack(fill="x")
        ttk.Button(button_row, text="Choose File", command=self.pick_file, style="Accent.TButton").pack(side="left")
        ttk.Button(button_row, text="Run Scan", command=self.run_scan).pack(side="left", padx=(8, 0))
        ttk.Button(button_row, text="Save Report", command=self.save_report).pack(side="left", padx=(8, 0))

        stats_card = ttk.Frame(top, padding=16, style="Card.TFrame")
        stats_card.pack(side="left", fill="y", padx=(16, 0))
        ttk.Label(stats_card, text="Quick Notes", style="CardTitle.TLabel").pack(anchor="w")
        ttk.Label(
            stats_card,
            text="Reports show masked matches, timecodes, and local context from the subtitle line.",
            style="Body.TLabel",
            wraplength=220,
            justify="left",
        ).pack(anchor="w", pady=(8, 0))

        report_card = ttk.Frame(shell, padding=16, style="Card.TFrame")
        report_card.pack(fill="both", expand=True, pady=(16, 0))
        ttk.Label(report_card, text="Report", style="CardTitle.TLabel").pack(anchor="w")

        self.report_box = tk.Text(
            report_card,
            wrap="word",
            bg="#fffdf8",
            fg="#1d120f",
            borderwidth=0,
            highlightthickness=1,
            highlightbackground="#dcc9b7",
        )
        self.report_box.pack(fill="both", expand=True, pady=(12, 0))
        self.report_box.insert("1.0", "No report yet.\n")

        ttk.Label(shell, textvariable=self.status, style="Body.TLabel").pack(anchor="w", pady=(12, 0))

    def pick_file(self) -> None:
        raw = filedialog.askopenfilename(
            title="Select subtitle file",
            filetypes=[("Subtitle files", "*.srt *.vtt"), ("All files", "*.*")],
        )
        if not raw:
            return
        self.selected_file = Path(raw)
        self.file_label.configure(text=str(self.selected_file))
        self.status.set("Ready to scan.")

    def run_scan(self) -> None:
        if self.selected_file is None:
            messagebox.showwarning("No file", "Choose a .srt or .vtt file first.")
            return
        try:
            _, matches, report = scan_file(self.selected_file)
        except Exception as exc:
            messagebox.showerror("Scan failed", str(exc))
            return

        self.last_report = report
        self.report_box.delete("1.0", "end")
        self.report_box.insert("1.0", report)
        self.status.set(f"Scan complete. Matches found: {len(matches)}.")

    def save_report(self) -> None:
        if not self.last_report:
            messagebox.showwarning("No report", "Run a scan first.")
            return
        initial_name = "cussbuster-report.txt"
        if self.selected_file is not None:
            initial_name = f"{self.selected_file.stem}-cussbuster-report.txt"
        raw = filedialog.asksaveasfilename(
            title="Save report",
            defaultextension=".txt",
            initialfile=initial_name,
            filetypes=[("Text files", "*.txt"), ("All files", "*.*")],
        )
        if not raw:
            return
        Path(raw).write_text(self.last_report, encoding="utf-8")
        self.status.set("Report saved.")


def launch_gui() -> None:
    root = tk.Tk()
    CussBusterApp(root)
    root.mainloop()

