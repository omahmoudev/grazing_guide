import builtins
import os
import queue
import sys
import threading
import tkinter as tk
import tkinter.font as tkfont
from tkinter.scrolledtext import ScrolledText

import grazing_guide  # your CLI logic file with grazing_guide.main()

try:
    from PIL import Image, ImageTk, ImageDraw
except Exception as e:
    raise RuntimeError("This GUI requires Pillow. Install it with: pip install pillow") from e


# ---------------- PyInstaller-safe resource path ----------------
def resource_path(rel_path: str) -> str:
    base_path = getattr(sys, "_MEIPASS", os.path.abspath(os.path.dirname(__file__)))
    return os.path.join(base_path, rel_path)


# ---------------- Windows taskbar icon reliability ----------------
if sys.platform.startswith("win"):
    try:
        import ctypes

        ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("grazingguide.app")
    except Exception:
        pass


# ---------------- Queues & patched IO ----------------
in_q: "queue.Queue[str]" = queue.Queue()
out_q: "queue.Queue[str]" = queue.Queue()

_original_input = builtins.input
_original_print = builtins.print

closing = threading.Event()


def patched_input(prompt: str = "") -> str:
    if prompt:
        out_q.put(str(prompt))

    while not closing.is_set():
        try:
            return in_q.get(timeout=0.1)
        except queue.Empty:
            continue

    return "q"


def patched_print(*args, sep=" ", end="\n", **kwargs):
    out_q.put(sep.join(map(str, args)) + end)


# ---------------- Tk root ----------------
root = tk.Tk()
root.title("Grazing Guide")
root.geometry("980x640")
root.minsize(860, 560)


# ---------------- Fonts (Comic Sans + fallback, reduced by 40%) ----------------
def pick_font_family(*preferred):
    families = set(tkfont.families(root))
    for f in preferred:
        if f in families:
            return f
    return "TkDefaultFont"


FONT_FAMILY = pick_font_family("Comic Sans MS", "Comic Sans", "Segoe UI", "Arial")

# Previous: 22/29/22 -> reduced ~40% => 13/17/13
BASE_FONT = (FONT_FAMILY, 13)
TITLE_FONT = (FONT_FAMILY, 17, "bold")
BTN_FONT = (FONT_FAMILY, 13, "bold")


# ---------------- Icons ----------------
def load_icons():
    # icon.png for Tk (taskbar / window in many cases)
    try:
        png_path = resource_path("icon.png")
        if os.path.exists(png_path):
            img = Image.open(png_path).convert("RGBA")

            sizes = [16, 24, 32, 48, 64, 128, 256]
            icon_imgs = [ImageTk.PhotoImage(img.resize((s, s), Image.LANCZOS)) for s in sizes]

            root.iconphoto(True, *icon_imgs)
            root._icon_refs = icon_imgs  # keep alive
    except Exception:
        pass

    # icon.ico for Windows (classic iconbitmap)
    if sys.platform.startswith("win"):
        try:
            ico_path = resource_path("icon.ico")
            if os.path.exists(ico_path):
                root.iconbitmap(ico_path)
        except Exception:
            pass


load_icons()


# ---------------- Canvas (background + panel) ----------------
canvas = tk.Canvas(root, highlightthickness=0, bd=0)
canvas.pack(fill="both", expand=True)

_bg_imgtk = None
_panel_imgtk = None
_panel_item = None
_bg_item = None

# Panel style (more transparent)
PANEL_ALPHA = 140  # lower = more transparent (background shows more)
PANEL_RADIUS = 22
PANEL_BORDER_ALPHA = 210
PANEL_BORDER_WIDTH = 3

# Widget colors
TEXT_BG = "#f8fbff"
TEXT_FG = "#0f2a33"
ACCENT = "#1f3d4a"
BTN_BG = "#2a86a6"
BTN_BG_ACTIVE = "#226d86"


def make_rounded_panel(w: int, h: int) -> Image.Image:
    img = Image.new("RGBA", (w, h), (0, 0, 0, 0))
    d = ImageDraw.Draw(img)

    fill = (255, 255, 255, PANEL_ALPHA)
    outline = (31, 61, 74, PANEL_BORDER_ALPHA)

    d.rounded_rectangle(
        (0, 0, w - 1, h - 1),
        radius=PANEL_RADIUS,
        fill=fill,
        outline=outline,
        width=PANEL_BORDER_WIDTH,
    )
    return img


def draw_background_and_panel():
    global _bg_imgtk, _panel_imgtk, _panel_item, _bg_item

    w = canvas.winfo_width()
    h = canvas.winfo_height()
    if w < 10 or h < 10:
        return

    bg_path = resource_path("background.png")
    if os.path.exists(bg_path):
        bg = Image.open(bg_path).convert("RGBA")
        bg = bg.resize((w, h), Image.LANCZOS)
    else:
        bg = Image.new("RGBA", (w, h), (126, 200, 255, 255))

    _bg_imgtk = ImageTk.PhotoImage(bg)

    if _bg_item is None:
        _bg_item = canvas.create_image(0, 0, anchor="nw", image=_bg_imgtk)
    else:
        canvas.itemconfig(_bg_item, image=_bg_imgtk)

    margin = max(18, int(min(w, h) * 0.04))
    pw = w - margin * 2
    ph = h - margin * 2
    if pw < 200 or ph < 200:
        return

    panel_img = make_rounded_panel(pw, ph)
    _panel_imgtk = ImageTk.PhotoImage(panel_img)

    if _panel_item is None:
        _panel_item = canvas.create_image(margin, margin, anchor="nw", image=_panel_imgtk)
    else:
        canvas.coords(_panel_item, margin, margin)
        canvas.itemconfig(_panel_item, image=_panel_imgtk)

    place_widgets(margin, margin, pw, ph)


# ---------------- Widgets ----------------
title_lbl = tk.Label(
    root,
    text="Grazing Guide",
    fg=ACCENT,
    bg=TEXT_BG,
    font=TITLE_FONT,
)

output = ScrolledText(
    root,
    wrap="word",
    bg=TEXT_BG,
    fg=TEXT_FG,
    bd=0,
    relief="flat",
    highlightthickness=0,
    padx=16,
    pady=14,
    font=BASE_FONT,
)
output.configure(state="disabled")

entry_frame = tk.Frame(root, bg=TEXT_BG, bd=0, highlightthickness=0)
entry = tk.Entry(
    entry_frame,
    bg=TEXT_BG,
    fg=TEXT_FG,
    insertbackground=TEXT_FG,
    bd=0,
    relief="flat",
    highlightthickness=0,
    font=BASE_FONT,
)
entry.pack(fill="both", expand=True, padx=12, pady=8)

btn = tk.Button(
    root,
    text="Send",
    bg=BTN_BG,
    fg="white",
    activebackground=BTN_BG_ACTIVE,
    activeforeground="white",
    bd=0,
    relief="flat",
    font=BTN_FONT,
)

title_win = None
output_win = None
entry_win = None
btn_win = None


def place_widgets(x: int, y: int, w: int, h: int):
    global title_win, output_win, entry_win, btn_win

    pad = 30
    gap = 16
    title_h = 38   # reduced for smaller title font
    input_h = 48   # reduced for smaller entry font
    btn_w = 120    # reduced for smaller button font

    title_x = x + pad
    title_y = y + pad

    content_x = x + pad
    content_y = title_y + title_h + gap
    content_w = w - pad * 2
    content_h = h - (pad * 2 + title_h + gap + input_h + gap)

    entry_x = x + pad
    entry_y = y + h - pad - input_h
    entry_w = w - pad * 2 - btn_w - gap

    btn_x = entry_x + entry_w + gap
    btn_y = entry_y

    if title_win is None:
        title_win = canvas.create_window(title_x, title_y, anchor="nw", window=title_lbl)
    else:
        canvas.coords(title_win, title_x, title_y)

    if output_win is None:
        output_win = canvas.create_window(
            content_x, content_y, anchor="nw", window=output, width=content_w, height=content_h
        )
    else:
        canvas.coords(output_win, content_x, content_y)
        canvas.itemconfig(output_win, width=content_w, height=content_h)

    if entry_win is None:
        entry_win = canvas.create_window(
            entry_x, entry_y, anchor="nw", window=entry_frame, width=entry_w, height=input_h
        )
    else:
        canvas.coords(entry_win, entry_x, entry_y)
        canvas.itemconfig(entry_win, width=entry_w, height=input_h)

    if btn_win is None:
        btn_win = canvas.create_window(btn_x, btn_y, anchor="nw", window=btn, width=btn_w, height=input_h)
    else:
        canvas.coords(btn_win, btn_x, btn_y)
        canvas.itemconfig(btn_win, width=btn_w, height=input_h)


# ---------------- Quit handling ----------------
def request_quit(reason: str = "Exiting Grazing Guide..."):
    if closing.is_set():
        return
    closing.set()

    out_q.put("\n" + reason + "\n")

    try:
        entry.configure(state="disabled")
        btn.configure(state="disabled")
    except Exception:
        pass

    # Unblock CLI input if it's waiting
    try:
        in_q.put("q")
    except Exception:
        pass

    root.after(250, root.destroy)


def on_close():
    # Reliable close even if the CLI thread is blocked
    request_quit("Exiting Grazing Guide. See you soon!")
    try:
        os._exit(0)
    except Exception:
        pass


root.protocol("WM_DELETE_WINDOW", on_close)


# ---------------- Send input ----------------
def send(event=None):
    text = entry.get().strip()
    entry.delete(0, "end")

    if not text:
        return

    if text.lower() == "q":
        request_quit("Exiting Grazing Guide. See you soon!")
        try:
            os._exit(0)
        except Exception:
            pass
        return

    in_q.put(text)


btn.configure(command=send)
entry.bind("<Return>", send)
entry.focus_set()


# ---------------- Run main in thread ----------------
def run_main():
    builtins.input = patched_input
    builtins.print = patched_print
    try:
        grazing_guide.main()
    except Exception as e:
        out_q.put(f"\n[GUI wrapper] Error: {e}\n")
    finally:
        builtins.input = _original_input
        builtins.print = _original_print

        if not closing.is_set():
            root.after(0, lambda: request_quit("Program finished. Closing..."))


threading.Thread(target=run_main, daemon=True).start()


# ---------------- Output pump ----------------
def pump():
    while True:
        try:
            msg = out_q.get_nowait()
        except queue.Empty:
            break
        output.configure(state="normal")
        output.insert("end", msg)
        output.see("end")
        output.configure(state="disabled")

    root.after(40, pump)


# ---------------- Resize redraw ----------------
def on_resize(event=None):
    draw_background_and_panel()


root.bind("<Configure>", on_resize)

root.after(0, draw_background_and_panel)
pump()
root.mainloop()
