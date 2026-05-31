import tkinter as tk
from theme import THEME, FONT_HEAD, rounded_rect


class BarChart:

    def __init__(self, parent: tk.Frame):
        wrap = tk.Frame(parent, bg=THEME["border"], padx=1, pady=1)
        wrap.pack(fill=tk.X, pady=(4, 0))
        self.canvas = tk.Canvas(wrap, bg=THEME["surface"],
                                height=300, highlightthickness=0)
        self.canvas.pack(fill=tk.X)

    def draw(self, data: list[int], colors: list[str] | None = None,
             highlight: int | None = None, bar_color: str = THEME["bar_default"]):
        c = self.canvas
        c.delete("all")
        if not data:
            return

        c.update_idletasks()
        cw      = c.winfo_width()  or 860
        ch      = c.winfo_height() or 300
        n       = len(data)
        pad_x   = 44
        pad_top = 28
        pad_bot = 32
        gap     = 4
        avail_w = cw - 2 * pad_x
        bar_w   = max(16, (avail_w - gap * (n - 1)) / n)
        max_val = max(data) if max(data) else 1
        chart_h = ch - pad_top - pad_bot

        if colors is None:
            colors = [bar_color] * n

        for pct in (0.25, 0.5, 0.75, 1.0):
            gy = pad_top + chart_h * (1 - pct)
            c.create_line(pad_x - 8, gy, cw - pad_x + 8, gy,
                          fill=THEME["border"], dash=(4, 6))
            c.create_text(pad_x - 10, gy, text=str(int(max_val * pct)),
                          anchor="e", fill=THEME["text_dim"],
                          font=("Segoe UI", 8))

        for i, (val, clr) in enumerate(zip(data, colors)):
            x0 = pad_x + i * (bar_w + gap)
            x1 = x0 + bar_w
            bh = max(4, (val / max_val) * chart_h)
            y0 = pad_top + chart_h - bh
            y1 = pad_top + chart_h

            c.create_rectangle(
                x0 + 2, y0 + 2,
                x1 + 2, y1 + 2,
                fill="#1a1a1a",
                outline=""
            )

            rounded_rect(
                c, x0, y0, x1, y1,
                r=5,
                fill=clr,
                outline=""
            )

            lx = (x0 + x1) / 2
            if i == highlight:
                c.create_oval(lx-14, y0-22, lx+14, y0-2,
                              fill=THEME["bar_active"], outline="")
                c.create_text(lx, y0-12, text=str(val),
                              fill="white", font=("Segoe UI", 9, "bold"))
            else:
                c.create_text(lx, y0-10, text=str(val),
                              fill=THEME["text"], font=("Segoe UI", 9, "bold"))


            c.create_text(lx, y1+12, text=f"[{i}]",
                          fill=THEME["text_dim"], font=("Segoe UI", 8))


class BucketView:

    def __init__(self, parent: tk.Frame):
        tk.Label(parent, text="BUCKET VIEW  (digit-by-digit distribution)",
                 font=FONT_HEAD, bg=THEME["bg"],
                 fg=THEME["text_dim"]).pack(anchor="w", pady=(10, 4))
        wrap = tk.Frame(parent, bg=THEME["border"], padx=1, pady=1)
        wrap.pack(fill=tk.X)
        self.canvas = tk.Canvas(wrap, bg=THEME["surface"],
                                height=190, highlightthickness=0)
        self.canvas.pack(fill=tk.X)

    def clear(self):
        self.canvas.delete("all")

    def draw(self, buckets: list[list[int]], exp: int, current: int | None = None):
        c = self.canvas
        c.delete("all")
        c.update_idletasks()
        cw = c.winfo_width()  or 860
        ch = c.winfo_height() or 190

        place_names = {1: "1s (units)", 10: "10s", 100: "100s", 1000: "1000s"}
        place_str   = place_names.get(exp, f"{exp}s")
        cur_digit   = (current // exp) % 10 if current is not None else -1

        c.create_text(
            cw // 2,
            18,
            text=f"Distributing by {place_str} digit",
            font=("Segoe UI", 11, "bold"),
            fill=THEME["accent2"]
        )

        col_w = cw / 10
        pad_y = 42
        max_items = max((len(b) for b in buckets), default=1)
        box_h     = ch - pad_y - 20
        item_h    = max(14, min(24, box_h // max(max_items, 1)))

        for d in range(10):
            bx0 = d * col_w + 3
            bx1 = bx0 + col_w - 6
            by0 = pad_y
            by1 = ch - 8

            box_fill = THEME["surface2"] if d != cur_digit else "#2a1f3d"
            rounded_rect(c, bx0, by0, bx1, by1, r=5,
                         fill=box_fill, outline=THEME["border"])

            lbl_fg = THEME["accent"] if d == cur_digit else THEME["text_dim"]
            c.create_text((bx0+bx1)/2, by0-10,
                          text=str(d), font=FONT_HEAD, fill=lbl_fg)

            if len(buckets[d]) > 0:
                c.create_text((bx0+bx1)/2, by0+6,
                              text="IN↓", font=("Segoe UI", 6),
                              fill=THEME["text_dim"])

            bucket = buckets[d]
            for j, num in enumerate(bucket):

                slot = len(bucket) - 1 - j
                iy0 = by0 + 10 + slot * item_h + 2
                iy1 = iy0 + item_h - 2
                if iy1 > by1 - 16:
                    break
                is_newest = (j == len(bucket) - 1 and d == cur_digit)
                fill = THEME["bar_active"] if is_newest else THEME["accent"]
                rounded_rect(c, bx0+4, iy0, bx1-4, iy1, r=3, fill=fill, outline="")
                c.create_text((bx0+bx1)/2, (iy0+iy1)/2,
                              text=str(num),
                              font=("Courier New", 8, "bold"), fill="white")

            if len(buckets[d]) > 0:
                c.create_text((bx0+bx1)/2, by1-7,
                              text="OUT↑", font=("Segoe UI", 6),
                              fill=THEME["text_dim"])
