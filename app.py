import tkinter as tk
from tkinter import messagebox, colorchooser
import random
import time

from theme      import THEME, FONT_TITLE, FONT_HEAD, FONT_BODY, FONT_SMALL
from visualizer import BarChart, BucketView
from sorter     import radix_steps

PLACEHOLDER = "e.g.  85, 62, 97, 41, 78, 55"


class EduSortApp:

    # ─────────────────────────────────────────
    #  Init
    # ─────────────────────────────────────────
    def __init__(self, root: tk.Tk):
        self.root = root
        self.root.title("EduSort  ·  Radix Sort Visualizer")
        self.root.configure(bg=THEME["bg"])
        self.root.minsize(1100, 820)

        self.display_data  : list[int] = []   # what is currently drawn
        self.bar_color     : str       = THEME["bar_default"]
        self.is_sorting    : bool      = False
        self.is_paused     : bool      = False
        self._after_id                 = None
        self._steps        : list      = []
        self._step_idx     : int       = 0
        self.placement_count : int     = 0
        self.start_time    : float     = 0.0
        self._history      : list      = []   # for Previous Step

        self._build_ui()

    # ─────────────────────────────────────────
    #  UI — top level
    # ─────────────────────────────────────────
    def _build_ui(self):
        wrap = tk.Frame(self.root, bg=THEME["bg"])
        wrap.pack(fill=tk.BOTH, expand=True, padx=24, pady=18)

        self._build_header(wrap)

        body = tk.Frame(wrap, bg=THEME["bg"])
        body.pack(fill=tk.BOTH, expand=True, pady=(12, 0))

        left  = tk.Frame(body, bg=THEME["bg"])
        right = tk.Frame(body, bg=THEME["bg"], width=270)
        left.pack (side=tk.LEFT,  fill=tk.BOTH, expand=True)
        right.pack(side=tk.RIGHT, fill=tk.Y,    padx=(14, 0))
        right.pack_propagate(False)

        self._build_input_row(left)
        self._build_chart_area(left)
        self._build_stats_row(left)
        self._build_control_panel(right)

    # ─────────────────────────────────────────
    #  Header
    # ─────────────────────────────────────────
    def _build_header(self, p):
        tk.Frame(p, bg=THEME["accent"], height=3).pack(fill=tk.X)
        row = tk.Frame(p, bg=THEME["bg"])
        row.pack(fill=tk.X, pady=(6, 0))
        tk.Label(row, text="EDUSORT", font=FONT_TITLE,
                 bg=THEME["bg"], fg=THEME["accent"]).pack(side=tk.LEFT)
        tk.Label(row, text="  ·  Radix Sort Visualizer",
                 font=("Courier New", 14),
                 bg=THEME["bg"], fg=THEME["text_dim"]).pack(side=tk.LEFT, pady=(4, 0))
        self.status_lbl = tk.Label(row, text="● READY",
                                   font=FONT_SMALL, bg=THEME["surface2"],
                                   fg=THEME["success"], padx=10, pady=4)
        self.status_lbl.pack(side=tk.RIGHT)

    # ─────────────────────────────────────────
    #  Input row
    # ─────────────────────────────────────────
    def _build_input_row(self, p):
        tk.Label(p, text="INPUT GRADES", font=FONT_HEAD,
                 bg=THEME["bg"], fg=THEME["text_dim"]).pack(anchor="w", pady=(0, 4))

        row = tk.Frame(p, bg=THEME["bg"])
        row.pack(fill=tk.X, pady=(0, 10))

        ef = tk.Frame(row, bg=THEME["border"], padx=1, pady=1)
        ef.pack(side=tk.LEFT, fill=tk.X, expand=True)
        self.entry = tk.Entry(ef, font=FONT_BODY,
                              bg=THEME["surface"], fg=THEME["text_dim"],
                              insertbackground=THEME["text"],
                              relief=tk.FLAT, width=40)
        self.entry.pack(fill=tk.X, ipady=7, ipadx=6)
        self.entry.insert(0, PLACEHOLDER)
        self.entry.bind("<FocusIn>",  self._ph_clear)
        self.entry.bind("<FocusOut>", self._ph_restore)
        self.entry.bind("<Return>",   lambda _: self.start_sort())

        self._btn(row, "⚡ Random",  self.generate_random, THEME["accent"],  ml=6)
        self._btn(row, "▶  Start",   self.start_sort,      "#16a34a",        ml=4)
        self.pause_btn = self._btn(row, "⏸  Pause", self.toggle_pause,
                                   THEME["warn"], ml=4)
        self.prev_btn = self._btn(row, "⏮  Prev", self.prev_step,
                                  THEME["accent2"], ml=4)
        self.prev_btn.config(state=tk.DISABLED)
        self._btn(row, "↺  Reset",   self.reset,           THEME["danger"],  ml=4)

    def _btn(self, parent, text, cmd, color, ml=0):
        b = tk.Button(parent, text=text, command=cmd,
                      bg=color, fg="white", font=FONT_SMALL,
                      relief=tk.FLAT, padx=10, pady=6,
                      activebackground=color, activeforeground="white",
                      cursor="hand2")
        b.pack(side=tk.LEFT, padx=(ml, 0))
        return b

    # ─────────────────────────────────────────
    #  Chart area (bar + buckets)
    # ─────────────────────────────────────────
    def _build_chart_area(self, p):
        lrow = tk.Frame(p, bg=THEME["bg"])
        lrow.pack(fill=tk.X)
        tk.Label(lrow, text="BAR GRAPH", font=FONT_HEAD,
                 bg=THEME["bg"], fg=THEME["text_dim"]).pack(side=tk.LEFT)
        self.info_lbl = tk.Label(lrow, text="Enter grades and press Start",
                                 font=FONT_SMALL, bg=THEME["bg"], fg=THEME["accent"])
        self.info_lbl.pack(side=tk.RIGHT)

        self.bar_chart   = BarChart(p)
        self.bucket_view = BucketView(p)

    # ─────────────────────────────────────────
    #  Stats bar
    # ─────────────────────────────────────────
    def _build_stats_row(self, p):
        f = tk.Frame(p, bg=THEME["surface2"], pady=7, padx=12)
        f.pack(fill=tk.X, pady=(10, 0))

        def sl(txt, fg=THEME["text"]):
            lbl = tk.Label(f, text=txt, font=FONT_SMALL,
                           bg=THEME["surface2"], fg=fg)
            lbl.pack(side=tk.LEFT, padx=12)
            return lbl

        self.pass_lbl    = sl("PASS: 0",        THEME["accent"])
        self.digit_lbl   = sl("DIGIT: —",        THEME["accent2"])
        self.time_lbl    = sl("TIME: 0.00s",      THEME["warn"])
        self.cmp_lbl     = sl("PLACEMENTS: 0",    THEME["text"])
        self.result_lbl  = tk.Label(f, text="", font=FONT_HEAD,
                                    bg=THEME["surface2"], fg=THEME["success"])
        self.result_lbl.pack(side=tk.RIGHT, padx=12)

    # ─────────────────────────────────────────
    #  Control panel
    # ─────────────────────────────────────────
    def _build_control_panel(self, p):
        tk.Label(p, text="CONTROLS", font=FONT_HEAD,
                 bg=THEME["bg"], fg=THEME["text_dim"]).pack(anchor="w", pady=(0, 8))

        # speed — snaps to exact multiples of 100ms
        self._section(p, "ANIMATION SPEED  (ms)")
        self.speed_var = tk.IntVar(value=500)
        tk.Scale(p, variable=self.speed_var, from_=100, to=2000,
                 resolution=100,
                 orient=tk.HORIZONTAL,
                 bg=THEME["surface2"], fg=THEME["text"],
                 troughcolor=THEME["border"],
                 highlightthickness=0, relief=tk.FLAT,
                 font=FONT_SMALL, showvalue=True
                 ).pack(fill=tk.X, pady=(0, 4))
        tick_row = tk.Frame(p, bg=THEME["bg"])
        tick_row.pack(fill=tk.X, pady=(0, 10))
        for ms in ("100", "500", "1000", "1500", "2000"):
            tk.Label(tick_row, text=ms, font=("Segoe UI", 7),
                     bg=THEME["bg"], fg=THEME["text_dim"]).pack(side=tk.LEFT, expand=True)

        # array size
        self._section(p, "RANDOM ARRAY SIZE")
        sr = tk.Frame(p, bg=THEME["bg"])
        sr.pack(fill=tk.X, pady=(0, 10))
        self.size_var = tk.IntVar(value=10)
        for s in (6, 10, 15, 20):
            tk.Radiobutton(sr, text=str(s), variable=self.size_var, value=s,
                           font=FONT_SMALL, bg=THEME["bg"], fg=THEME["text"],
                           selectcolor=THEME["surface2"],
                           activebackground=THEME["bg"]).pack(side=tk.LEFT)

        # value range
        self._section(p, "VALUE RANGE")
        self.range_var = tk.StringVar(value="0-99")
        for rng in ("0-99", "0-999", "50-100"):
            tk.Radiobutton(p, text=rng, variable=self.range_var, value=rng,
                           font=FONT_SMALL, bg=THEME["bg"], fg=THEME["text"],
                           selectcolor=THEME["surface2"],
                           activebackground=THEME["bg"]).pack(anchor="w")

        # bar color
        self._section(p, "BAR COLOR")
        cg = tk.Frame(p, bg=THEME["bg"])
        cg.pack(fill=tk.X, pady=(0, 4))
        presets = [
            ("#6c63ff", "Violet"), ("#00d4aa", "Mint"),
            ("#ff4d6d", "Red"),    ("#ffb347", "Amber"),
            ("#38bdf8", "Sky"),    ("#f472b6", "Pink"),
        ]
        for i, (clr, _) in enumerate(presets):
            tk.Button(cg, bg=clr, width=3, relief=tk.FLAT, cursor="hand2",
                      activebackground=clr,
                      command=lambda c=clr: self._set_color(c)
                      ).grid(row=i // 3, column=i % 3, padx=3, pady=3)
        tk.Button(p, text="Custom color…", font=FONT_SMALL,
                  bg=THEME["surface2"], fg=THEME["text"],
                  relief=tk.FLAT, cursor="hand2",
                  command=self._pick_color).pack(fill=tk.X, pady=(4, 10))

        # step log
        self._section(p, "STEP LOG")
        lw = tk.Frame(p, bg=THEME["border"], padx=1, pady=1)
        lw.pack(fill=tk.BOTH, expand=True, pady=(0, 4))
        self.log = tk.Text(lw, font=("Courier New", 9),
                           bg=THEME["surface"], fg=THEME["text_dim"],
                           relief=tk.FLAT, wrap=tk.WORD,
                           state=tk.DISABLED, height=10)
        sb = tk.Scrollbar(lw, command=self.log.yview, bg=THEME["surface2"])
        self.log.config(yscrollcommand=sb.set)
        sb.pack(side=tk.RIGHT, fill=tk.Y)
        self.log.pack(fill=tk.BOTH, expand=True)

        # legend
        self._section(p, "LEGEND")
        for clr, lbl in [
            (self.bar_color,      "Default"),
            (THEME["bar_active"], "Being placed"),
            (THEME["bar_done"],   "Sorted ✔"),
        ]:
            row = tk.Frame(p, bg=THEME["bg"])
            row.pack(fill=tk.X, pady=1)
            tk.Frame(row, bg=clr, width=14, height=14).pack(side=tk.LEFT, padx=(0, 6))
            tk.Label(row, text=lbl, font=FONT_SMALL,
                     bg=THEME["bg"], fg=THEME["text_dim"]).pack(side=tk.LEFT)

    def _section(self, p, title):
        tk.Label(p, text=title, font=("Courier New", 9, "bold"),
                 bg=THEME["bg"], fg=THEME["text_dim"]).pack(anchor="w", pady=(8, 2))

    # ─────────────────────────────────────────
    #  Placeholder
    # ─────────────────────────────────────────
    def _ph_clear(self, _):
        if self.entry.get() == PLACEHOLDER:
            self.entry.delete(0, tk.END)
            self.entry.config(fg=THEME["text"])

    def _ph_restore(self, _):
        if not self.entry.get().strip():
            self.entry.insert(0, PLACEHOLDER)
            self.entry.config(fg=THEME["text_dim"])

    # ─────────────────────────────────────────
    #  Color
    # ─────────────────────────────────────────
    def _set_color(self, c):
        self.bar_color = c
        if self.display_data and not self.is_sorting:
            self.bar_chart.draw(self.display_data, bar_color=c)

    def _pick_color(self):
        res = colorchooser.askcolor(color=self.bar_color, title="Pick bar color")
        if res and res[1]:
            self._set_color(res[1])

    # ─────────────────────────────────────────
    #  Log
    # ─────────────────────────────────────────
    def _log(self, msg: str):
        self.log.config(state=tk.NORMAL)
        self.log.insert(tk.END, msg + "\n")
        self.log.see(tk.END)
        self.log.config(state=tk.DISABLED)

    def _log_clear(self):
        self.log.config(state=tk.NORMAL)
        self.log.delete("1.0", tk.END)
        self.log.config(state=tk.DISABLED)

    # ─────────────────────────────────────────
    #  Status badge
    # ─────────────────────────────────────────
    def _status(self, txt: str, fg: str):
        self.status_lbl.config(text=f"● {txt}", fg=fg)

    # ─────────────────────────────────────────
    #  Stats reset
    # ─────────────────────────────────────────
    def _reset_stats(self):
        self.placement_count = 0
        self.pass_lbl.config (text="PASS: 0")
        self.digit_lbl.config(text="DIGIT: —")
        self.time_lbl.config (text="TIME: 0.00s")
        self.cmp_lbl.config  (text="PLACEMENTS: 0")
        self.result_lbl.config(text="")

    # ─────────────────────────────────────────
    #  Public controls
    # ─────────────────────────────────────────
    def generate_random(self):
        if self.is_sorting:
            return
        lo, hi = map(int, self.range_var.get().split("-"))
        data = [random.randint(lo, hi) for _ in range(self.size_var.get())]
        self.display_data = data
        self.entry.delete(0, tk.END)
        self.entry.config(fg=THEME["text"])
        self.entry.insert(0, ", ".join(map(str, data)))
        self._reset_stats()
        self._log_clear()
        self.bucket_view.clear()
        self.bar_chart.draw(data, bar_color=self.bar_color)
        self._log(f"Generated {len(data)} values in [{lo}, {hi}]:")
        self._log(f"  {data}")

    def start_sort(self):
        if self.is_sorting:
            return
        raw = self.entry.get().strip()
        if not raw or raw == PLACEHOLDER:
            messagebox.showerror("No data", "Enter grades or generate random data first.")
            return
        try:
            parts = [p.strip() for p in raw.replace(";", ",").split(",") if p.strip()]
            parsed = list(map(int, parts))
            if len(parsed) < 2:
                raise ValueError("Need at least 2 values.")
            if any(v < 0 for v in parsed):
                raise ValueError("All values must be non-negative integers.")
        except ValueError as exc:
            messagebox.showerror("Bad input", str(exc))
            return

        # sorter works on its own copy — display_data tracks what to draw
        self.display_data = list(parsed)
        self._reset_stats()
        self._log_clear()
        self.bucket_view.clear()
        self.bar_chart.draw(self.display_data, bar_color=self.bar_color)
        self._log(f"Input:  {self.display_data}")
        self._log(f"Max = {max(self.display_data)}\n")

        # pre-build all steps (pure logic, no UI calls inside sorter)
        self._steps    = list(radix_steps(parsed))
        self._step_idx = 0
        self._history  = []

        self.is_sorting = True
        self.is_paused  = False
        self.start_time = time.time()
        self._status("SORTING", THEME["accent"])
        self.pause_btn.config(text="⏸  Pause", bg=THEME["warn"])
        self._schedule_next()

    def toggle_pause(self):
        if not self.is_sorting:
            return
        self.is_paused = not self.is_paused
        if self.is_paused:
            self.pause_btn.config(text="▶  Resume", bg="#16a34a")
            self._status("PAUSED", THEME["warn"])
            if self._after_id:
                self.root.after_cancel(self._after_id)
                self._after_id = None
            # show Prev button only when paused and history exists
            self._update_prev_btn()
        else:
            self.pause_btn.config(text="⏸  Pause", bg=THEME["warn"])
            self._status("SORTING", THEME["accent"])
            self.prev_btn.config(state=tk.DISABLED)
            self._schedule_next()

    def reset(self):
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None
        self.is_sorting  = False
        self.is_paused   = False
        self._steps      = []
        self._step_idx   = 0
        self._history    = []
        self.display_data = []
        self.bar_chart.canvas.delete("all")
        self.bucket_view.clear()
        self.entry.delete(0, tk.END)
        self.entry.insert(0, PLACEHOLDER)
        self.entry.config(fg=THEME["text_dim"])
        self.info_lbl.config(text="Enter grades and press Start")
        self._reset_stats()
        self._log_clear()
        self._status("READY", THEME["success"])
        self.pause_btn.config(text="⏸  Pause", bg=THEME["warn"])
        self.prev_btn.config(state=tk.DISABLED)

    # ─────────────────────────────────────────
    #  Previous step
    # ─────────────────────────────────────────
    def _update_prev_btn(self):
        """Enable/disable Prev button based on history availability."""
        if self._history:
            self.prev_btn.config(state=tk.NORMAL)
        else:
            self.prev_btn.config(state=tk.DISABLED)

    def prev_step(self):
        """Step back to the previous state (only available while paused)."""
        if not self.is_paused or not self._history:
            return
        snap = self._history.pop()
        self._step_idx       = snap["step_idx"] - 1   # re-point before the step we un-did
        self.display_data    = list(snap["display_data"])
        self.placement_count = snap["placement_count"]
        self.cmp_lbl.config(text=f"PLACEMENTS: {self.placement_count}")

        # Re-draw the previous step's visuals
        if self._step_idx > 0:
            prev = self._steps[self._step_idx - 1]
            self._redraw_step(prev)
        else:
            # Back to the very beginning
            self.bar_chart.draw(self.display_data, bar_color=self.bar_color)
            self.bucket_view.clear()
            self.pass_lbl.config(text="PASS: 0")
            self.digit_lbl.config(text="DIGIT: —")
            self.info_lbl.config(text="Stepped back to start")

        self._update_prev_btn()

    def _redraw_step(self, step: dict):
        """Re-render a step's visuals without mutating state (for going backwards)."""
        kind = step["kind"]
        if kind == "pass_start":
            self.pass_lbl.config(text=f"PASS: {step['pass']}")
            self.digit_lbl.config(text=f"DIGIT: {step['place_str']}")
            self.info_lbl.config(text=f"Pass {step['pass']} — sorting by {step['place_str']} digit")
            self.bar_chart.draw(self.display_data, bar_color=self.bar_color)
            self.bucket_view.clear()
        elif kind == "distribute":
            n      = len(self.display_data)
            colors = [self.bar_color] * n
            if step["src_idx"] < n:
                colors[step["src_idx"]] = THEME["bar_active"]
            self.bar_chart.draw(self.display_data, colors=colors,
                                highlight=step["src_idx"], bar_color=self.bar_color)
            self.bucket_view.draw(step["buckets"], step["exp"], current=step["val"])
        elif kind == "collect":
            n      = len(self.display_data)
            placed = set(step["placed"])
            colors = [THEME["bar_done"] if j in placed else self.bar_color for j in range(n)]
            if step["dst_idx"] < n:
                colors[step["dst_idx"]] = THEME["bar_active"]
            self.bar_chart.draw(self.display_data, colors=colors,
                                highlight=step["dst_idx"], bar_color=self.bar_color)
            self.bucket_view.draw(step["buckets"], step["exp"], current=step["val"])
        elif kind == "pass_end":
            self.bar_chart.draw(self.display_data,
                                colors=[THEME["bar_done"]] * len(self.display_data),
                                bar_color=self.bar_color)
            self.bucket_view.clear()

    # ─────────────────────────────────────────
    #  Non-blocking scheduler
    # ─────────────────────────────────────────
    def _schedule_next(self):
        """Schedule exactly one step after `speed_var` ms. Never blocks."""
        if not self.is_sorting or self.is_paused:
            return
        self._after_id = self.root.after(self.speed_var.get(), self._run_step)

    def _run_step(self):
        self._after_id = None
        if not self.is_sorting:
            return

        # consumed all steps → finished
        if self._step_idx >= len(self._steps):
            self._finish()
            return

        step = self._steps[self._step_idx]
        self._step_idx += 1

        # "done" step = sorter signals completion
        if step["kind"] == "done":
            self.display_data = step["arr"]
            self._finish()
            return

        # apply the step visually
        self._apply_step(step)

        # update elapsed time
        elapsed = time.time() - self.start_time
        self.time_lbl.config(text=f"TIME: {elapsed:.2f}s")

        # queue the next step
        self._schedule_next()

    # ─────────────────────────────────────────
    #  Step → UI
    # ─────────────────────────────────────────
    def _apply_step(self, step: dict):
        #
        self._history.append({
            "step_idx":        self._step_idx,   # already incremented
            "display_data":    list(self.display_data),
            "placement_count": self.placement_count,
        })
        kind = step["kind"]
        if kind == "pass_start":
            self.pass_lbl.config (text=f"PASS: {step['pass']}")
            self.digit_lbl.config(text=f"DIGIT: {step['place_str']}")
            self.info_lbl.config(
                text=f"Pass {step['pass']} — sorting by {step['place_str']} digit")
            self._log(f"── Pass {step['pass']}  ·  {step['place_str']} ──")

        elif kind == "distribute":
            self.placement_count += 1
            self.cmp_lbl.config(text=f"PLACEMENTS: {self.placement_count}")
            n      = len(self.display_data)
            colors = [self.bar_color] * n
            colors[step["src_idx"]] = THEME["bar_active"]
            self.bar_chart.draw(self.display_data, colors=colors,
                                highlight=step["src_idx"],
                                bar_color=self.bar_color)
            self.bucket_view.draw(step["buckets"], step["exp"], current=step["val"])
            self._log(f"  {step['val']}  →  bucket[{step['digit']}]")

        elif kind == "collect":
            self.placement_count += 1
            self.cmp_lbl.config(text=f"PLACEMENTS: {self.placement_count}")
            self.display_data = list(step["arr"])
            n      = len(self.display_data)
            placed = set(step["placed"])
            colors = [THEME["bar_done"] if j in placed else self.bar_color
                      for j in range(n)]
            colors[step["dst_idx"]] = THEME["bar_active"]
            self.bar_chart.draw(self.display_data, colors=colors,
                                highlight=step["dst_idx"],
                                bar_color=self.bar_color)
            self.bucket_view.draw(step["buckets"], step["exp"], current=step["val"])
            self._log(f"  bucket[{step['digit']}] → [{step['dst_idx']}] = {step['val']}")

        elif kind == "pass_end":
            self.display_data = list(step["arr"])
            self.bar_chart.draw(self.display_data,
                                colors=[THEME["bar_done"]] * len(self.display_data),
                                bar_color=self.bar_color)
            self.bucket_view.clear()
            self._log(f"  State after pass: {self.display_data}\n")

    # ─────────────────────────────────────────
    #  Finish
    # ─────────────────────────────────────────
    def _finish(self):
        self.is_sorting = False
        if self._after_id:
            self.root.after_cancel(self._after_id)
            self._after_id = None

        total = time.time() - self.start_time
        self.time_lbl.config(text=f"TIME: {total:.3f}s")
        self.info_lbl.config(text="✔  Sort complete!")
        self._status("DONE", THEME["success"])
        self.bar_chart.draw(self.display_data,
                            colors=[THEME["bar_done"]] * len(self.display_data),
                            bar_color=self.bar_color)
        self.bucket_view.clear()
        self.pause_btn.config(text="⏸  Pause", bg=THEME["warn"])
        self.prev_btn.config(state=tk.DISABLED)
        result = ", ".join(map(str, self.display_data))
        self.result_lbl.config(text=f"Sorted: {result}")
        self._log(f"\n✔  Finished in {total:.3f}s  ·  {self.placement_count} placements")
        self._log(f"Result: {result}")
