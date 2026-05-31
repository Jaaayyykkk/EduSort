THEME = {
    "bg":          "#0f1117",
    "surface":     "#1a1d27",
    "surface2":    "#22263a",
    "border":      "#2e3250",
    "accent":      "#6c63ff",
    "accent2":     "#00d4aa",
    "text":        "#e8eaf6",
    "text_dim":    "#7c82a8",
    "danger":      "#ff4d6d",
    "warn":        "#ffb347",
    "success":     "#00d4aa",
    "bar_active":  "#ff4d6d",
    "bar_done":    "#00d4aa",
    "bar_default": "#6c63ff",
}

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_HEAD  = ("Segoe UI", 12, "bold")
FONT_BODY  = ("Segoe UI", 11)
FONT_SMALL = ("Segoe UI", 10)


def rounded_rect(canvas, x0, y0, x1, y1, r=6, **kw):
    pts = [
        x0+r, y0,    x1-r, y0,
        x1,   y0,    x1,   y0+r,
        x1,   y1-r,  x1,   y1,
        x1-r, y1,    x0+r, y1,
        x0,   y1,    x0,   y1-r,
        x0,   y0+r,  x0,   y0,
        x0+r, y0,
    ]
    return canvas.create_polygon(pts, smooth=True, **kw)
