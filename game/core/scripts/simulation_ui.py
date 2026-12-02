"""Desktop workspace for starting simulations and reviewing saved runs."""
from concurrent.futures import ThreadPoolExecutor
from copy import copy
from dataclasses import dataclass
from queue import Empty, SimpleQueue
from secrets import randbelow
from threading import Thread
from time import monotonic
import tkinter as tk
from tkinter import ttk
import traceback

from scripts.simulate import STRATEGIES, Progress, RunResult, run_simulation, validate_args
from scripts.simulation_history import DIFFICULTIES, MODE_LABELS, SavedRun, read_history
from scripts.simulation_labels import strategy_label
from scripts.simulation_summary import existing_visuals, prepare_legacy_visuals

STAGE_LABELS = {
    "prepare": "กำลังเตรียมตัวจำลอง",
    "simulation": "กำลังจำลองเกม",
    "training": "กำลัง train โมเดล",
    "charts": "กำลังสร้างกราฟ",
    "report": "กำลังบันทึกผลสรุป",
}

BACKGROUND = "#f3f6fb"
SURFACE = "#ffffff"
INK = "#172635"
MUTED = "#4d6174"
ACCENT = "#205baf"


@dataclass(frozen=True)
class RunFailure:
    message: str


class ChartView(ttk.Frame):
    def __init__(self, parent, path):
        from PIL import Image

        super().__init__(parent, style="Surface.TFrame")
        with Image.open(path) as file:
            self.image = file.copy()
        self.label = tk.Label(self, background=SURFACE, borderwidth=0)
        self.label.place(relx=.5, rely=.5, anchor="center")
        self.preview = None
        self.resize_job = None
        self.bind("<Configure>", self.schedule_resize)

    def destroy(self):
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
        super().destroy()

    def schedule_resize(self, event):
        if self.resize_job is not None:
            self.after_cancel(self.resize_job)
        self.resize_job = self.after(65, self.resize, event.width, event.height)

    def resize(self, width, height):
        from PIL import Image, ImageTk

        self.resize_job = None
        if width <= 24 or height <= 24:
            return
        image = self.image.copy()
        image.thumbnail((width - 24, height - 24), Image.Resampling.LANCZOS)
        self.preview = ImageTk.PhotoImage(image, master=self)
        self.label.configure(image=self.preview)


class RunOptions:
    def __init__(self, owner):
        self.owner = owner
        args = owner.args
        dialog = self.dialog = tk.Toplevel(owner.root)
        dialog.title("Simulate · ตั้งค่ารอบใหม่")
        dialog.transient(owner.root)
        dialog.resizable(False, False)

        frame = ttk.Frame(dialog, padding=20)
        frame.pack(fill="both", expand=True)
        frame.columnconfigure(1, weight=1)
        mode = "evaluation" if args.evaluate else "train-only" if args.train_only else "simulation+train" if args.train else "simulation"
        self.mode = tk.StringVar(value=MODE_LABELS[mode])
        self.runs = tk.StringVar(value=str(args.runs))
        self.seed = tk.StringVar(value=owner.seed_text)
        self.levels = {level: tk.BooleanVar(value=not args.difficulty or level in args.difficulty)
                       for level in DIFFICULTIES}
        self.plots = tk.BooleanVar(value=args.plots)
        all_strategies = "กลยุทธ์เดิมทั้งหมด"
        self.choices = {strategy_label(strategy): [strategy] for strategy in ("learned", *STRATEGIES)}
        self.choices[all_strategies] = None
        strategy = ", ".join(map(strategy_label, args.strategy)) if args.strategy else all_strategies
        if args.strategy and len(args.strategy) > 1:
            self.choices[strategy] = args.strategy
        self.baseline_choices = {strategy_label(strategy): strategy for strategy in STRATEGIES}
        self.strategy = tk.StringVar(value=strategy)
        self.baseline = tk.StringVar(value=strategy_label(args.baseline))

        def label(row, text):
            field = ttk.Label(frame, text=text)
            field.grid(row=row, column=0, sticky="w", padx=(0, 14), pady=5)
            return field

        label(0, "โหมด")
        mode_input = ttk.Combobox(frame, state="readonly", textvariable=self.mode, values=tuple(MODE_LABELS.values()))
        mode_input.grid(row=0, column=1, sticky="ew")
        mode_input.bind("<<ComboboxSelected>>", self.update_mode)
        self.strategy_label = label(1, "กลยุทธ์")
        self.strategy_input = ttk.Combobox(frame, state="readonly", width=24)
        self.strategy_input.grid(row=1, column=1, sticky="ew")
        label(2, "จำนวนเกมต่อระดับ")
        self.runs_input = ttk.Entry(frame, textvariable=self.runs)
        self.runs_input.grid(row=2, column=1, sticky="ew")
        label(3, "Seed (เว้นว่างเพื่อสุ่ม)")
        ttk.Entry(frame, textvariable=self.seed).grid(row=3, column=1, sticky="ew")
        label(4, "ระดับความยาก")
        levels = ttk.Frame(frame)
        levels.grid(row=4, column=1, sticky="w")
        self.level_inputs = []
        for index, (level, selected) in enumerate(self.levels.items()):
            item = ttk.Checkbutton(levels, text=level.title(), variable=selected)
            item.grid(row=index // 2, column=index % 2, sticky="w", padx=(0, 12), pady=2)
            self.level_inputs.append(item)
        self.plot_input = ttk.Checkbutton(frame, text="สร้างกราฟรายสัปดาห์แยกตามระดับ", variable=self.plots)
        self.plot_input.grid(row=5, column=1, sticky="w", pady=(7, 0))
        self.error = ttk.Label(frame, foreground="#9f2828", wraplength=420)
        self.error.grid(row=6, column=0, columnspan=2, sticky="w", pady=(10, 0))
        actions = ttk.Frame(frame)
        actions.grid(row=7, column=0, columnspan=2, sticky="e", pady=(8, 0))
        ttk.Button(actions, text="ยกเลิก", command=dialog.destroy).pack(side="left", padx=(0, 8))
        self.confirm = ttk.Button(actions, text="เริ่มจำลอง", style="Primary.TButton", command=self.submit)
        self.confirm.pack(side="left")
        dialog.bind("<Escape>", lambda _: dialog.destroy())
        dialog.bind("<Return>", lambda _: self.submit())
        self.update_mode()
        dialog.grab_set()
        mode_input.focus_set()

    def update_mode(self, event=None):
        training_only = self.mode.get() == MODE_LABELS["train-only"]
        evaluating = self.mode.get() == MODE_LABELS["evaluation"]
        self.strategy_label.configure(text="กลยุทธ์ที่ใช้เทียบ" if evaluating else "กลยุทธ์")
        self.strategy_input.configure(
            textvariable=self.baseline if evaluating else self.strategy,
            values=tuple(self.baseline_choices if evaluating else self.choices),
            state="disabled" if training_only else "readonly",
        )
        self.runs_input.configure(state="disabled" if training_only else "normal")
        for widget in [*self.level_inputs, self.plot_input]:
            widget.state(["disabled"] if training_only else ["!disabled"])
        self.confirm.configure(text="เริ่ม train" if training_only else "เริ่มจำลอง")

    def submit(self):
        args = copy(self.owner.args)
        mode = self.mode.get()
        args.evaluate = mode == MODE_LABELS["evaluation"]
        args.train_only = mode == MODE_LABELS["train-only"]
        args.train = mode == MODE_LABELS["simulation+train"]
        levels = [level for level, value in self.levels.items() if value.get()]
        if not levels and not args.train_only:
            self.error.configure(text="เลือกระดับความยากอย่างน้อย 1 ระดับ")
            return
        raw_seed = self.seed.get().strip()
        try:
            args.runs = args.runs if args.train_only else int(self.runs.get())
            args.seed = int(raw_seed) if raw_seed else randbelow(2**31)
        except ValueError:
            self.error.configure(text="จำนวนเกมและ Seed ต้องเป็นจำนวนเต็ม")
            return
        args.difficulty = levels or None
        args.strategy = None if args.evaluate else self.choices[self.strategy.get()]
        args.baseline = self.baseline_choices[self.baseline.get()]
        args.plots = self.plots.get()
        if args.evaluate:
            args.exploration = 0.0
        try:
            validate_args(args)
        except ValueError as error:
            self.error.configure(text=str(error))
            return
        self.dialog.destroy()
        self.owner.seed_text = raw_seed
        self.owner.start(args)


class SimulatorWindow:
    def __init__(self, root, args, seed_text=""):
        self.root = root
        self.args = args
        self.seed_text = seed_text
        self.queue = SimpleQueue()
        self.active = False
        self.options = None
        self.records = {}
        self.displayed_key = None
        self.visual_jobs = {}
        self.visual_workers = ThreadPoolExecutor(max_workers=1, thread_name_prefix="salary-history")

        root.title("Salary Survival · Simulator")
        root.geometry("1220x820")
        root.minsize(860, 550)
        root.configure(background=BACKGROUND)
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.set_styles()

        shell = ttk.Frame(root)
        shell.pack(fill="both", expand=True, padx=20, pady=16)
        header = ttk.Frame(shell)
        header.pack(fill="x", pady=(0, 12))
        ttk.Label(header, text="Salary Survival", style="Title.TLabel").pack(side="left")
        self.start_button = ttk.Button(header, text="Simulate", style="Primary.TButton", command=self.open_options)
        self.start_button.pack(side="right")

        self.progress_card = ttk.Frame(shell, style="Surface.TFrame", padding=(14, 10))
        self.status = ttk.Label(self.progress_card, style="Status.TLabel")
        self.status.pack(side="top", anchor="w")
        self.detail = ttk.Label(self.progress_card, style="SurfaceMuted.TLabel", wraplength=780)
        self.detail.pack(side="top", anchor="w", pady=(2, 6))
        self.progress = ttk.Progressbar(self.progress_card, style="Batch.Horizontal.TProgressbar", mode="indeterminate")
        self.progress.pack(fill="x")
        self.elapsed = ttk.Label(self.progress_card, style="SurfaceMuted.TLabel")
        self.elapsed.pack(side="top", anchor="e", pady=(3, 0))

        self.body = ttk.Frame(shell)
        self.body.pack(fill="both", expand=True)
        self.body.columnconfigure(1, weight=1)
        self.body.rowconfigure(0, weight=1)

        sidebar = ttk.Frame(self.body, style="Surface.TFrame", padding=(10, 10))
        sidebar.grid(row=0, column=0, sticky="ns", padx=(0, 12))
        history_header = ttk.Frame(sidebar, style="Surface.TFrame")
        history_header.pack(fill="x", pady=(0, 8))
        ttk.Label(history_header, text="ประวัติการจำลอง", style="Status.TLabel").pack(side="left")
        ttk.Button(history_header, text="รีเฟรช", command=self.refresh_history).pack(side="right")
        scroll = ttk.Scrollbar(sidebar)
        scroll.pack(side="right", fill="y")
        self.history = ttk.Treeview(sidebar, columns=("time", "mode", "wins"), show="headings",
                                    selectmode="browse", yscrollcommand=scroll.set)
        scroll.configure(command=self.history.yview)
        for field, label, width in (("time", "เวลาเริ่ม", 148), ("mode", "โหมด", 108), ("wins", "ชนะ", 62)):
            self.history.heading(field, text=label, anchor="w")
            self.history.column(field, width=width, stretch=False)
        self.history.pack(fill="both", expand=True)
        self.history.bind("<<TreeviewSelect>>", self.select_history)

        self.content = ttk.Frame(self.body)
        self.content.grid(row=0, column=1, sticky="nsew")
        self.refresh_history()

    def set_styles(self):
        style = ttk.Style(self.root)
        style.theme_use("clam")
        style.configure("TFrame", background=BACKGROUND)
        style.configure("Surface.TFrame", background=SURFACE)
        style.configure("Title.TLabel", background=BACKGROUND, foreground=INK, font=("TkDefaultFont", 23, "bold"))
        style.configure("Status.TLabel", background=SURFACE, foreground=INK, font=("TkDefaultFont", 15, "bold"))
        style.configure("Muted.TLabel", background=BACKGROUND, foreground=MUTED, font=("TkDefaultFont", 12))
        style.configure("SurfaceMuted.TLabel", background=SURFACE, foreground=MUTED, font=("TkDefaultFont", 12))
        style.configure("Primary.TButton", background=ACCENT, foreground=SURFACE, padding=(16, 7),
                        font=("TkDefaultFont", 13, "bold"))
        style.map("Primary.TButton", background=[("disabled", "#dbe2ec"), ("active", "#184c98")],
                  foreground=[("disabled", MUTED), ("!disabled", SURFACE)])
        style.configure("Batch.Horizontal.TProgressbar", thickness=7, background=ACCENT, troughcolor="#e6edf8",
                        bordercolor="#e6edf8", lightcolor=ACCENT, darkcolor=ACCENT)
        style.configure("TNotebook", background=BACKGROUND, borderwidth=0)
        style.configure("TNotebook.Tab", padding=(14, 8), font=("TkDefaultFont", 12))
        style.map("TNotebook.Tab", background=[("selected", SURFACE)], foreground=[("selected", ACCENT)])
        style.configure("Treeview", rowheight=29, background=SURFACE, fieldbackground=SURFACE, foreground=INK)
        style.configure("Treeview.Heading", padding=(4, 6), background="#eaf0f8", foreground=MUTED)
        style.map("Treeview", background=[("selected", "#dceaff")], foreground=[("selected", INK)])

    def open_options(self):
        if self.options and self.options.dialog.winfo_exists():
            self.options.dialog.lift()
        elif not self.active:
            self.options = RunOptions(self)

    def refresh_history(self, preferred=None):
        selected = self.history.selection()
        key = str(preferred) if preferred else (selected[0] if selected else None)
        self.records = {run.key: run for run in read_history(self.args.experience_dir)}
        self.history.delete(*self.history.get_children())
        for run in self.records.values():
            wins = f"{run.wins}/{run.games}" if run.games is not None and run.wins is not None else "—"
            self.history.insert("", "end", iid=run.key, values=(
                run.started.strftime("%Y-%m-%d %H:%M:%S"), MODE_LABELS.get(run.mode, run.mode or "—"), wins,
            ))
        self.displayed_key = None
        if self.records:
            key = key if key in self.records else next(iter(self.records))
            self.history.selection_set(key)
            self.history.see(key)
            self.show_run(self.records[key])
        else:
            self.clear_content()
            ttk.Label(self.content, text="ยังไม่มีผลจำลอง กด Simulate เพื่อเริ่มรอบแรก",
                      style="Muted.TLabel").pack(expand=True)

    def select_history(self, event=None):
        selected = self.history.selection()
        if selected and selected[0] in self.records and selected[0] != self.displayed_key:
            self.show_run(self.records[selected[0]])

    def clear_content(self):
        for child in self.content.winfo_children():
            child.destroy()

    def show_run(self, run: SavedRun):
        self.clear_content()
        self.displayed_key = run.key
        overview = ttk.Frame(self.content, style="Surface.TFrame", padding=(12, 10))
        overview.pack(fill="x", pady=(0, 8))
        heading = ttk.Frame(overview, style="Surface.TFrame")
        heading.pack(fill="x")
        title = ttk.Label(heading, text=run.started.strftime("%Y-%m-%d  %H:%M:%S"), style="Status.TLabel")
        title.pack(side="left")
        if run.log_path:
            ttk.Button(heading, text="คัดลอกพาธ log", command=lambda: self.copy_log_path(run.log_path)).pack(side="right")
        facts = [MODE_LABELS.get(run.mode, run.mode) or "ผลจำลอง"]
        if run.difficulties:
            facts.append(", ".join(level.title() for level in run.difficulties))
        if run.games is not None:
            facts.append(f"{run.games:,} เกม")
        if run.games and run.wins is not None:
            facts.append(f"ชนะ {run.wins:,} ({run.wins / run.games:.2%})")
        ttk.Label(overview, text="  ·  ".join(facts), style="SurfaceMuted.TLabel").pack(anchor="w", pady=(3, 0))

        notebook = ttk.Notebook(self.content)
        self.notebook = notebook
        notebook.pack(fill="both", expand=True)
        overview_tab = None
        if run.log_path:
            overview_tab = ttk.Frame(notebook, style="Surface.TFrame")
            notebook.add(overview_tab, text="ภาพรวม")
        chart_tabs = {}
        for difficulty, path in run.charts.items():
            tab = ttk.Frame(notebook, style="Surface.TFrame")
            self.add_chart(tab, path)
            chart_tabs[difficulty] = tab
            notebook.add(tab, text=difficulty.title())
        if overview_tab is not None:
            notebook.select(overview_tab)
            self.load_visuals(notebook, overview_tab, run)
        elif chart_tabs:
            notebook.select(chart_tabs.get("normal", next(iter(chart_tabs.values()))))

    def add_chart(self, parent, path):
        try:
            ChartView(parent, path).pack(fill="both", expand=True)
        except (OSError, ImportError) as error:
            ttk.Label(parent, text=f"เปิดกราฟไม่ได้ ({error})", style="Muted.TLabel").pack(expand=True)

    def load_visuals(self, notebook, overview, run):
        log = run.log_path
        try:
            if log.name == "summary.log":
                directory = log.parent
            else:
                directory = self.args.experience_dir / "summary-cache" / f"{log.stem}-{log.stat().st_mtime_ns}"
            visuals = existing_visuals(directory)
        except OSError as error:
            ttk.Label(overview, text=f"เปิดสรุปไม่ได้ ({error})", style="Muted.TLabel").pack(expand=True)
            return
        if directory in self.visual_jobs:
            future = self.visual_jobs[directory]
        elif "summary" in visuals:
            self.mount_visuals(notebook, overview, visuals)
            return
        else:
            future = self.visual_workers.submit(prepare_legacy_visuals, log, directory)
            self.visual_jobs[directory] = future

        ttk.Label(overview, text="กำลังสร้างกราฟสรุป", style="Muted.TLabel").pack(expand=True)
        self.poll_visuals(notebook, overview, directory, future)

    def poll_visuals(self, notebook, overview, directory, future):
        if not notebook.winfo_exists():
            return
        if not future.done():
            self.root.after(75, self.poll_visuals, notebook, overview, directory, future)
            return
        self.visual_jobs.pop(directory, None)
        try:
            visuals = future.result()
        except Exception as error:
            for child in overview.winfo_children():
                child.destroy()
            ttk.Label(overview, text=f"สร้างกราฟสรุปไม่ได้ ({error})", style="Muted.TLabel").pack(expand=True)
        else:
            self.mount_visuals(notebook, overview, visuals)

    def mount_visuals(self, notebook, overview, visuals):
        for child in overview.winfo_children():
            child.destroy()
        self.add_chart(overview, visuals["summary"])
        if "activity" in visuals:
            activity = ttk.Frame(notebook, style="Surface.TFrame")
            self.add_chart(activity, visuals["activity"])
            notebook.insert(1 if len(notebook.tabs()) > 1 else "end", activity, text="คำสั่งและการ์ด")

    def copy_log_path(self, path):
        self.root.clipboard_clear()
        self.root.clipboard_append(str(path))

    def start(self, args):
        if self.active:
            return
        self.args = args
        self.active = True
        self.started = monotonic()
        self.last_simulation = None
        self.start_button.state(["disabled"])
        self.status.configure(text=STAGE_LABELS["prepare"])
        self.detail.configure(text="ผลของรอบใหม่จะเพิ่มในประวัติเมื่อเสร็จ")
        self.progress.configure(mode="indeterminate")
        self.progress.start(14)
        self.progress_card.pack(fill="x", before=self.body, pady=(0, 10))
        Thread(target=self.run, args=(args,), name="salary-simulation").start()
        self.root.after(50, self.poll)

    def run(self, args):
        try:
            result = run_simulation(args, on_progress=self.queue.put)
        except Exception as error:
            traceback.print_exc()
            self.queue.put(RunFailure(str(error)))
        else:
            self.queue.put(result)

    def poll(self):
        minutes, seconds = divmod(int(monotonic() - self.started), 60)
        self.elapsed.configure(text=f"เวลา {minutes:02d}:{seconds:02d}")
        try:
            while True:
                event = self.queue.get_nowait()
                if isinstance(event, Progress):
                    self.update_progress(event)
                else:
                    self.finish(event)
                    return
        except Empty:
            self.root.after(75, self.poll)

    def update_progress(self, update):
        self.status.configure(text=STAGE_LABELS[update.stage])
        if update.stage == "simulation":
            self.last_simulation = update
            self.progress.stop()
            self.progress.configure(mode="determinate", maximum=update.total, value=update.completed)
            text = f"จบ {update.completed:,}/{update.total:,} เกม   ·   ชนะ {update.wins:,}"
            if update.difficulty:
                outcome = "ชนะ" if update.game_won else "แพ้"
                strategy = strategy_label(update.strategy)
                text += f"   ·   ล่าสุด {update.difficulty.title()} / {strategy} · {outcome} · ฿{update.remaining_money:,}"
            self.detail.configure(text=text)
        elif self.progress["mode"] != "indeterminate":
            self.progress.configure(mode="indeterminate")
            self.progress.start(14)

    def finish(self, result: RunResult | RunFailure):
        self.active = False
        self.start_button.state(["!disabled"])
        self.progress.stop()
        self.root.deiconify()
        if isinstance(result, RunFailure):
            self.status.configure(text="รอบนี้ทำงานไม่สำเร็จ")
            self.detail.configure(text=result.message)
            return
        self.progress_card.pack_forget()
        self.refresh_history(preferred=result.log_path)

    def close(self):
        if self.active:
            self.root.withdraw()
        else:
            self.visual_workers.shutdown(wait=False, cancel_futures=True)
            self.root.destroy()


def launch(root, args, seed_text=""):
    SimulatorWindow(root, args, seed_text)
    root.mainloop()
    return 0
