from __future__ import annotations

import csv
import ctypes
import json
import random
import sys
import time
import tkinter as tk
from pathlib import Path
from tkinter import font as tkfont
from tkinter import colorchooser, messagebox, ttk


APP_TITLE = "日语单词卡片"
KEY_COLOR = "#010203"

if getattr(sys, "frozen", False):
    BASE_DIR = Path(sys.executable).resolve().parent
    RESOURCE_DIR = Path(getattr(sys, "_MEIPASS", BASE_DIR))
else:
    BASE_DIR = Path(__file__).resolve().parent
    RESOURCE_DIR = BASE_DIR

EXTERNAL_WORDS_PATH = BASE_DIR / "words.csv"
WORDS_PATH = (
    EXTERNAL_WORDS_PATH
    if EXTERNAL_WORDS_PATH.exists()
    else RESOURCE_DIR / "words.csv"
)
SETTINGS_PATH = BASE_DIR / "settings.json"

DEFAULT_SETTINGS = {
    "interval_seconds": 120,
    "font_size": 32,
    "card_width": 370,
    "card_height": 240,
    "card_opacity_percent": 0,
    "text_opacity_percent": 100,
    "text_color": "#202124",
    "show_reading": True,
    "show_example": False,
    "double_click_romaji": True,
    "position_x": None,
    "position_y": None,
}

UI_BG = "#F8F8F6"
UI_TEXT = "#202124"
UI_MUTED = "#747A85"
UI_LINE = "#E1E3E6"

HIRAGANA_ROMAJI = {
    "あ": "a",
    "い": "i",
    "う": "u",
    "え": "e",
    "お": "o",
    "か": "ka",
    "き": "ki",
    "く": "ku",
    "け": "ke",
    "こ": "ko",
    "さ": "sa",
    "し": "shi",
    "す": "su",
    "せ": "se",
    "そ": "so",
    "た": "ta",
    "ち": "chi",
    "つ": "tsu",
    "て": "te",
    "と": "to",
    "な": "na",
    "に": "ni",
    "ぬ": "nu",
    "ね": "ne",
    "の": "no",
    "は": "ha",
    "ひ": "hi",
    "ふ": "fu",
    "へ": "he",
    "ほ": "ho",
    "ま": "ma",
    "み": "mi",
    "む": "mu",
    "め": "me",
    "も": "mo",
    "や": "ya",
    "ゆ": "yu",
    "よ": "yo",
    "ら": "ra",
    "り": "ri",
    "る": "ru",
    "れ": "re",
    "ろ": "ro",
    "わ": "wa",
    "を": "o",
    "ん": "n",
    "が": "ga",
    "ぎ": "gi",
    "ぐ": "gu",
    "げ": "ge",
    "ご": "go",
    "ざ": "za",
    "じ": "ji",
    "ず": "zu",
    "ぜ": "ze",
    "ぞ": "zo",
    "だ": "da",
    "ぢ": "ji",
    "づ": "zu",
    "で": "de",
    "ど": "do",
    "ば": "ba",
    "び": "bi",
    "ぶ": "bu",
    "べ": "be",
    "ぼ": "bo",
    "ぱ": "pa",
    "ぴ": "pi",
    "ぷ": "pu",
    "ぺ": "pe",
    "ぽ": "po",
    "ぁ": "a",
    "ぃ": "i",
    "ぅ": "u",
    "ぇ": "e",
    "ぉ": "o",
    "ゃ": "ya",
    "ゅ": "yu",
    "ょ": "yo",
    "ゔ": "vu",
}

YOUON_ROMAJI = {
    "きゃ": "kya",
    "きゅ": "kyu",
    "きょ": "kyo",
    "しゃ": "sha",
    "しゅ": "shu",
    "しょ": "sho",
    "ちゃ": "cha",
    "ちゅ": "chu",
    "ちょ": "cho",
    "にゃ": "nya",
    "にゅ": "nyu",
    "にょ": "nyo",
    "ひゃ": "hya",
    "ひゅ": "hyu",
    "ひょ": "hyo",
    "みゃ": "mya",
    "みゅ": "myu",
    "みょ": "myo",
    "りゃ": "rya",
    "りゅ": "ryu",
    "りょ": "ryo",
    "ぎゃ": "gya",
    "ぎゅ": "gyu",
    "ぎょ": "gyo",
    "じゃ": "ja",
    "じゅ": "ju",
    "じょ": "jo",
    "びゃ": "bya",
    "びゅ": "byu",
    "びょ": "byo",
    "ぴゃ": "pya",
    "ぴゅ": "pyu",
    "ぴょ": "pyo",
}


def normalize_kana(text: str) -> str:
    normalized = []
    for character in text:
        code = ord(character)
        if 0x30A1 <= code <= 0x30F6:
            normalized.append(chr(code - 0x60))
        elif character == "ヵ":
            normalized.append("か")
        elif character == "ヶ":
            normalized.append("け")
        else:
            normalized.append(character)
    return "".join(normalized)


def kana_to_romaji(text: str) -> str:
    kana = normalize_kana(text)
    output: list[str] = []
    pending_gemination = False
    index = 0

    while index < len(kana):
        character = kana[index]
        pair = kana[index : index + 2]
        pair_romaji = YOUON_ROMAJI.get(pair)

        if character == "っ":
            pending_gemination = True
            index += 1
            continue

        if character in "〜～":
            output.append("~")
            index += 1
            continue

        if character == "ー":
            for previous in reversed(output):
                vowel = next((item for item in reversed(previous) if item in "aiueo"), "")
                if vowel:
                    output.append(vowel)
                    break
            index += 1
            continue

        if pair_romaji:
            romaji = pair_romaji
            consumed = 2
        else:
            romaji = HIRAGANA_ROMAJI.get(character, character)
            consumed = 1

        if pending_gemination:
            if romaji.startswith("ch"):
                output.append("t")
            elif romaji.startswith("sh"):
                output.append("s")
            elif romaji.startswith("ts"):
                output.append("t")
            elif romaji and romaji[0] in "bcdfghjklmnpqrstvwxyz":
                output.append(romaji[0])
            pending_gemination = False

        if character == "ん":
            next_index = index + 1
            next_character = kana[next_index : next_index + 1]
            next_pair = kana[next_index : next_index + 2]
            next_romaji = YOUON_ROMAJI.get(next_pair) or HIRAGANA_ROMAJI.get(next_character, "")
            output.append(
                "n'" if next_romaji and next_romaji[:1] in "aeiouy" else "n"
            )
        else:
            output.append(romaji)
        index += consumed

    return "".join(output)


def enable_windows_dpi_awareness() -> None:
    try:
        ctypes.windll.shcore.SetProcessDpiAwareness(1)
    except Exception:
        try:
            ctypes.windll.user32.SetProcessDPIAware()
        except Exception:
            pass


def load_settings() -> dict:
    settings = dict(DEFAULT_SETTINGS)
    try:
        with SETTINGS_PATH.open("r", encoding="utf-8") as handle:
            saved = json.load(handle)
        if isinstance(saved, dict):
            for key in DEFAULT_SETTINGS:
                if key in saved:
                    settings[key] = saved[key]
            if "text_opacity_percent" not in saved and "opacity_percent" in saved:
                settings["text_opacity_percent"] = saved["opacity_percent"]
            color = settings.get("text_color")
            if not (
                isinstance(color, str)
                and len(color) == 7
                and color.startswith("#")
                and all(character in "0123456789abcdefABCDEF" for character in color[1:])
            ):
                settings["text_color"] = DEFAULT_SETTINGS["text_color"]
    except (OSError, json.JSONDecodeError):
        pass
    return settings


def save_settings(settings: dict) -> None:
    try:
        with SETTINGS_PATH.open("w", encoding="utf-8") as handle:
            json.dump(settings, handle, ensure_ascii=False, indent=2)
    except OSError:
        pass


def load_words() -> list[dict[str, str]]:
    required = {"japanese", "reading", "meaning", "example", "example_cn"}
    with WORDS_PATH.open("r", encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if not reader.fieldnames or not required.issubset(set(reader.fieldnames)):
            raise ValueError("词库缺少必要列。")
        words = []
        for row in reader:
            word = {key: (row.get(key) or "").strip() for key in required}
            if word["japanese"] and word["meaning"]:
                words.append(word)
    return words


def clamp(value: int, minimum: int, maximum: int) -> int:
    return max(minimum, min(maximum, value))


def rounded_rectangle(
    canvas: tk.Canvas,
    x1: float,
    y1: float,
    x2: float,
    y2: float,
    radius: float,
    **kwargs: object,
) -> int:
    points = [
        x1 + radius,
        y1,
        x2 - radius,
        y1,
        x2,
        y1,
        x2,
        y1 + radius,
        x2,
        y2 - radius,
        x2,
        y2,
        x2 - radius,
        y2,
        x1 + radius,
        y2,
        x1,
        y2,
        x1,
        y2 - radius,
        x1,
        y1 + radius,
        x1,
        y1,
    ]
    return canvas.create_polygon(
        points,
        smooth=True,
        splinesteps=24,
        **kwargs,
    )


class SettingsDialog(tk.Toplevel):
    def __init__(self, app: "JapaneseWordCardApp") -> None:
        super().__init__(app)
        self.app = app
        self.title("卡片设置")
        self.configure(bg=UI_BG)
        self.resizable(False, False)
        self.attributes("-topmost", True)
        self.transient(app)
        self.protocol("WM_DELETE_WINDOW", self.close)

        width, height = 410, 680
        screen_x = app.winfo_rootx()
        screen_y = app.winfo_rooty()
        x = clamp(screen_x - width - 16, 10, app.winfo_screenwidth() - width - 10)
        y = clamp(screen_y, 10, app.winfo_screenheight() - height - 10)
        self.geometry(f"{width}x{height}+{x}+{y}")

        self.interval_var = tk.StringVar(value=str(app.settings["interval_seconds"]))
        self.font_var = tk.StringVar(value=str(app.settings["font_size"]))
        self.width_var = tk.StringVar(value=str(app.settings["card_width"]))
        self.height_var = tk.StringVar(value=str(app.settings["card_height"]))
        self.card_opacity_var = tk.StringVar(
            value=str(app.settings["card_opacity_percent"])
        )
        self.text_opacity_var = tk.StringVar(
            value=str(app.settings["text_opacity_percent"])
        )
        self.text_color = str(app.settings["text_color"])
        self.reading_var = tk.BooleanVar(value=bool(app.settings["show_reading"]))
        self.example_var = tk.BooleanVar(value=bool(app.settings["show_example"]))
        self.romaji_var = tk.BooleanVar(
            value=bool(app.settings["double_click_romaji"])
        )

        self._configure_styles()
        self._build_ui()
        self.after(20, self._finish_open)

    def _configure_styles(self) -> None:
        style = ttk.Style(self)
        try:
            style.theme_use("clam")
        except tk.TclError:
            pass
        style.configure(
            "Card.TEntry",
            fieldbackground="#FFFFFF",
            foreground=UI_TEXT,
            bordercolor=UI_LINE,
            lightcolor=UI_LINE,
            darkcolor=UI_LINE,
            padding=6,
            font=(self.app.ui_font, 10),
        )
        style.configure(
            "Card.TSpinbox",
            fieldbackground="#FFFFFF",
            foreground=UI_TEXT,
            bordercolor=UI_LINE,
            arrowsize=13,
            padding=5,
            font=(self.app.ui_font, 10),
        )
        style.configure(
            "Card.TCheckbutton",
            background=UI_BG,
            foreground=UI_TEXT,
            font=(self.app.ui_font, 10),
        )
        style.map("Card.TCheckbutton", background=[("active", UI_BG)])
        style.configure(
            "Simple.TButton",
            background="#FFFFFF",
            foreground=UI_TEXT,
            bordercolor=UI_LINE,
            lightcolor=UI_LINE,
            darkcolor=UI_LINE,
            padding=(15, 8),
            font=(self.app.ui_font, 10),
        )
        style.map("Simple.TButton", background=[("active", "#EFF0F2")])
        style.configure(
            "Accent.TButton",
            background=UI_TEXT,
            foreground="#FFFFFF",
            bordercolor=UI_TEXT,
            lightcolor=UI_TEXT,
            darkcolor=UI_TEXT,
            padding=(16, 8),
            font=(self.app.ui_font, 10, "bold"),
        )
        style.map("Accent.TButton", background=[("active", "#3B3E44")])

    def _build_ui(self) -> None:
        content = tk.Frame(self, bg=UI_BG)
        content.pack(fill="both", expand=True, padx=26, pady=22)

        tk.Label(
            content,
            text="卡片设置",
            bg=UI_BG,
            fg=UI_TEXT,
            font=(self.app.ui_font, 15, "bold"),
        ).pack(anchor="w")
        tk.Label(
            content,
            text="保持简单，只调整自己需要的内容。",
            bg=UI_BG,
            fg=UI_MUTED,
            font=(self.app.ui_font, 9),
        ).pack(anchor="w", pady=(3, 18))

        form = tk.Frame(content, bg=UI_BG)
        form.pack(fill="x")
        form.grid_columnconfigure(1, weight=1)

        self._add_spinbox(form, 0, "换词间隔", self.interval_var, 5, 3600, 5, "秒")
        self._add_spinbox(form, 1, "单词字号", self.font_var, 20, 64, 2, "号")
        self._add_spinbox(form, 2, "卡片宽度", self.width_var, 300, 1000, 10, "像素")
        self._add_spinbox(form, 3, "卡片高度", self.height_var, 220, 700, 10, "像素")
        self._add_spinbox(
            form, 4, "卡片不透明度", self.card_opacity_var, 0, 100, 5, "%"
        )
        self._add_spinbox(
            form, 5, "文字不透明度", self.text_opacity_var, 10, 100, 5, "%"
        )

        color_row = tk.Frame(form, bg=UI_BG)
        color_row.grid(row=6, column=0, columnspan=3, sticky="ew", pady=6)
        tk.Label(
            color_row,
            text="文字颜色",
            bg=UI_BG,
            fg=UI_TEXT,
            font=(self.app.ui_font, 9),
        ).pack(side="left")
        self.color_swatch = tk.Button(
            color_row,
            text="",
            bg=self.text_color,
            activebackground=self.text_color,
            relief="flat",
            bd=0,
            width=4,
            height=1,
            cursor="hand2",
            command=self._choose_text_color,
        )
        self.color_swatch.pack(side="right", padx=(8, 0))
        self.color_value_label = tk.Label(
            color_row,
            text=self.text_color.upper(),
            bg=UI_BG,
            fg=UI_MUTED,
            font=(self.app.ui_font, 9),
        )
        self.color_value_label.pack(side="right")
        ttk.Button(
            color_row,
            text="选择颜色…",
            style="Simple.TButton",
            command=self._choose_text_color,
        ).pack(side="right", padx=(0, 8))

        tk.Frame(content, bg=UI_LINE, height=1).pack(fill="x", pady=(15, 12))
        ttk.Checkbutton(
            content,
            text="显示假名读音",
            variable=self.reading_var,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=3)
        ttk.Checkbutton(
            content,
            text="显示例句（卡片较矮时会自动隐藏）",
            variable=self.example_var,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=3)
        ttk.Checkbutton(
            content,
            text="双击卡片显示 / 隐藏罗马音",
            variable=self.romaji_var,
            style="Card.TCheckbutton",
        ).pack(anchor="w", pady=3)

        tk.Label(
            content,
            text="卡片背景与文字使用彼此独立的不透明度。",
            bg=UI_BG,
            fg=UI_MUTED,
            font=(self.app.ui_font, 9),
        ).pack(anchor="w", pady=(13, 3))
        tk.Label(
            content,
            text="拖动文字可移动；拖动右下角可改尺寸；右键打开菜单。",
            bg=UI_BG,
            fg=UI_MUTED,
            font=(self.app.ui_font, 9),
        ).pack(anchor="w", pady=(0, 13))

        actions = tk.Frame(content, bg=UI_BG)
        actions.pack(fill="x", side="bottom")
        ttk.Button(
            actions,
            text="取消",
            style="Simple.TButton",
            command=self.close,
        ).pack(side="right")
        ttk.Button(
            actions,
            text="保存",
            style="Accent.TButton",
            command=self.save,
        ).pack(side="right", padx=(0, 8))

    def _add_spinbox(
        self,
        parent: tk.Frame,
        row: int,
        label: str,
        variable: tk.StringVar,
        minimum: int,
        maximum: int,
        increment: int,
        suffix: str,
    ) -> None:
        tk.Label(
            parent,
            text=label,
            bg=UI_BG,
            fg=UI_TEXT,
            font=(self.app.ui_font, 9),
        ).grid(row=row, column=0, sticky="w", pady=6)
        ttk.Spinbox(
            parent,
            from_=minimum,
            to=maximum,
            increment=increment,
            textvariable=variable,
            width=10,
            style="Card.TSpinbox",
        ).grid(row=row, column=1, sticky="ew", padx=(14, 7), pady=6)
        tk.Label(
            parent,
            text=suffix,
            bg=UI_BG,
            fg=UI_MUTED,
            font=(self.app.ui_font, 9),
            width=4,
            anchor="w",
        ).grid(row=row, column=2, sticky="w", pady=6)

    def _finish_open(self) -> None:
        self.lift()
        self.focus_force()
        try:
            self.grab_set()
        except tk.TclError:
            pass

    def _parse_int(
        self,
        variable: tk.StringVar,
        default: int,
        minimum: int,
        maximum: int,
    ) -> int:
        try:
            value = int(float(str(variable.get()).strip()))
        except (TypeError, ValueError):
            value = default
        value = clamp(value, minimum, maximum)
        variable.set(str(value))
        return value

    def _choose_text_color(self) -> None:
        _rgb, color = colorchooser.askcolor(
            color=self.text_color,
            title="选择文字颜色",
            parent=self,
        )
        if not color:
            return
        self.text_color = color
        self.color_swatch.configure(
            bg=self.text_color,
            activebackground=self.text_color,
        )
        self.color_value_label.configure(text=self.text_color.upper())

    def save(self) -> None:
        current = self.app.settings
        new_settings = dict(current)
        new_settings["interval_seconds"] = self._parse_int(
            self.interval_var, int(current["interval_seconds"]), 5, 3600
        )
        new_settings["font_size"] = self._parse_int(
            self.font_var, int(current["font_size"]), 20, 64
        )
        new_settings["card_width"] = self._parse_int(
            self.width_var, int(current["card_width"]), 300, 1000
        )
        new_settings["card_height"] = self._parse_int(
            self.height_var, int(current["card_height"]), 220, 700
        )
        new_settings["card_opacity_percent"] = self._parse_int(
            self.card_opacity_var, int(current["card_opacity_percent"]), 0, 100
        )
        new_settings["text_opacity_percent"] = self._parse_int(
            self.text_opacity_var, int(current["text_opacity_percent"]), 10, 100
        )
        new_settings["text_color"] = self.text_color
        new_settings["show_reading"] = bool(self.reading_var.get())
        new_settings["show_example"] = bool(self.example_var.get())
        new_settings["double_click_romaji"] = bool(self.romaji_var.get())
        self.app.apply_settings(new_settings)
        self.close()

    def close(self) -> None:
        try:
            self.grab_release()
        except tk.TclError:
            pass
        self.destroy()


class JapaneseWordCardApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.withdraw()
        self.title(APP_TITLE)
        self.overrideredirect(True)
        self.configure(bg=KEY_COLOR)
        self.attributes("-topmost", True)
        self.attributes("-transparentcolor", KEY_COLOR)
        self.protocol("WM_DELETE_WINDOW", self.exit_app)

        self.settings = load_settings()
        try:
            self.words = load_words()
            self.word_error: str | None = None
        except Exception as exc:
            self.words = []
            self.word_error = str(exc)

        available_fonts = set(tkfont.families(self))
        self.ui_font = next(
            (
                name
                for name in ("Microsoft YaHei UI", "Microsoft YaHei", "Segoe UI")
                if name in available_fonts
            ),
            "TkDefaultFont",
        )
        self.jp_font = next(
            (
                name
                for name in ("Yu Gothic UI", "Yu Gothic", "Meiryo UI", "MS Gothic")
                if name in available_fonts
            ),
            self.ui_font,
        )

        self.deck: list[dict[str, str]] = []
        self.current_word: dict[str, str] | None = None
        self.paused = False
        self.romaji_visible = False
        self.timer_id: str | None = None
        self.pending_click_id: str | None = None
        self.suppress_next_release = False
        self.next_due = 0.0
        self.drag_origin: tuple[int, int, int, int] | None = None
        self.resize_start: tuple[int, int, int, int] | None = None
        self.interaction: str | None = None
        self.was_dragged = False
        self.settings_dialog: SettingsDialog | None = None

        self.canvas = tk.Canvas(
            self,
            bg=KEY_COLOR,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.canvas.pack(fill="both", expand=True)
        self.text_window = tk.Toplevel(self)
        self.text_window.withdraw()
        self.text_window.overrideredirect(True)
        self.text_window.configure(bg=KEY_COLOR)
        self.text_window.attributes("-topmost", True)
        self.text_window.attributes("-transparentcolor", KEY_COLOR)
        self.text_canvas = tk.Canvas(
            self.text_window,
            bg=KEY_COLOR,
            highlightthickness=0,
            bd=0,
            cursor="hand2",
        )
        self.text_canvas.pack(fill="both", expand=True)
        self._bind_events()

        width = clamp(int(self.settings["card_width"]), 300, 1000)
        height = clamp(int(self.settings["card_height"]), 220, 700)
        card_opacity = (
            clamp(int(self.settings["card_opacity_percent"]), 0, 100) / 100
        )
        text_opacity = (
            clamp(int(self.settings["text_opacity_percent"]), 10, 100) / 100
        )
        x = self._initial_x(width)
        y = self._initial_y(height)
        self.geometry(f"{width}x{height}+{x}+{y}")
        self.text_window.geometry(f"{width}x{height}+{x}+{y}")
        self.attributes("-alpha", card_opacity)
        self.text_window.attributes("-alpha", text_opacity)

        if self.words:
            self.show_next_word(manual=False)
            self.after(80, self._show_surfaces)
        else:
            self.after(250, self._show_word_error)

    def _initial_x(self, width: int) -> int:
        saved = self.settings.get("position_x")
        if isinstance(saved, (int, float)):
            return clamp(int(saved), 0, max(0, self.winfo_screenwidth() - width))
        return max(20, self.winfo_screenwidth() - width - 34)

    def _initial_y(self, height: int) -> int:
        saved = self.settings.get("position_y")
        if isinstance(saved, (int, float)):
            return clamp(int(saved), 0, max(0, self.winfo_screenheight() - height - 12))
        return max(20, self.winfo_screenheight() - height - 72)

    def _bind_events(self) -> None:
        for surface in (self.canvas, self.text_canvas):
            surface.bind("<ButtonPress-1>", self._on_press)
            surface.bind("<B1-Motion>", self._on_drag)
            surface.bind("<ButtonRelease-1>", self._on_release)
            surface.bind("<Double-Button-1>", self._on_double_click)
            surface.bind("<Button-3>", self._show_menu)
            surface.bind("<MouseWheel>", self._on_wheel)
            surface.bind("<Motion>", self._on_motion)
        self.canvas.bind("<Configure>", self._on_root_canvas_configure)
        self.text_canvas.bind("<Configure>", self._on_text_canvas_configure)
        self.bind("<Configure>", self._on_root_configure)
        self.bind("<space>", lambda _event: self.show_next_word(manual=True))
        self.bind("<Escape>", lambda _event: self.exit_app())

    def _show_surfaces(self) -> None:
        self._make_nonactivating(self)
        self._make_nonactivating(self.text_window)
        self.deiconify()
        self.text_window.deiconify()
        self._sync_text_geometry()
        self.text_window.lift()

    def _make_nonactivating(self, window: tk.Misc) -> None:
        try:
            window.update_idletasks()
            hwnd = ctypes.windll.user32.GetParent(window.winfo_id())
            gwl_exstyle = -20
            ws_ex_noactivate = 0x08000000
            ws_ex_toolwindow = 0x00000080
            style = ctypes.windll.user32.GetWindowLongW(hwnd, gwl_exstyle)
            ctypes.windll.user32.SetWindowLongW(
                hwnd, gwl_exstyle, style | ws_ex_noactivate | ws_ex_toolwindow
            )
        except Exception:
            pass

    def _sync_text_geometry(self) -> None:
        if not hasattr(self, "text_window"):
            return
        self.text_window.geometry(
            f"{self.winfo_width()}x{self.winfo_height()}"
            f"+{self.winfo_x()}+{self.winfo_y()}"
        )

    def _on_root_configure(self, _event: tk.Event) -> None:
        self._sync_text_geometry()
        if self.current_word:
            self.draw_card()

    def _on_root_canvas_configure(self, _event: tk.Event) -> None:
        if self.current_word:
            self.draw_card()

    def _on_text_canvas_configure(self, _event: tk.Event) -> None:
        if self.current_word:
            self.draw_text()

    def _schedule_current_interval(self) -> None:
        self._cancel_timer()
        interval = max(5, int(self.settings["interval_seconds"]))
        self.next_due = time.monotonic() + interval
        self.timer_id = self.after(interval * 1000, self._timer_tick)

    def _timer_tick(self) -> None:
        self.timer_id = None
        if self.paused:
            return
        self.show_next_word(manual=False)

    def _cancel_timer(self) -> None:
        if self.timer_id:
            try:
                self.after_cancel(self.timer_id)
            except tk.TclError:
                pass
            self.timer_id = None

    def _next_from_deck(self) -> dict[str, str]:
        if not self.deck:
            self.deck = list(self.words)
            random.shuffle(self.deck)
            if (
                self.current_word
                and len(self.deck) > 1
                and self.deck[0] == self.current_word
            ):
                self.deck[0], self.deck[1] = self.deck[1], self.deck[0]
        return self.deck.pop(0)

    def show_next_word(self, manual: bool = True) -> None:
        if not self.words:
            return
        self.current_word = self._next_from_deck()
        self.romaji_visible = False
        self.draw_card()
        if manual and not self.paused:
            self._schedule_current_interval()
        elif not manual and not self.paused:
            self._schedule_current_interval()

    def draw_card(self) -> None:
        if not self.current_word:
            return
        self.canvas.delete("all")
        width = max(1, self.winfo_width())
        height = max(1, self.winfo_height())
        rounded_rectangle(
            self.canvas,
            2,
            2,
            width - 3,
            height - 3,
            18,
            fill="#FAFAF7",
            outline="#BCC1C8",
            width=1,
        )
        self._sync_text_geometry()
        self.draw_text()

    def draw_text(self) -> None:
        if not self.current_word:
            return
        self.text_canvas.delete("all")
        width = max(1, self.winfo_width())
        height = max(1, self.winfo_height())
        text_color = str(self.settings["text_color"])
        if self.paused and height >= 166:
            self.text_canvas.create_text(
                width - 42,
                18,
                text="已暂停",
                anchor="e",
                fill=text_color,
                font=(self.ui_font, 8),
            )
        if height >= 166:
            self.text_canvas.create_text(
                width - 17,
                17,
                text="···",
                anchor="e",
                fill="#A6AAB1",
                font=(self.ui_font, 11),
            )
        grip_x = width - 15
        grip_y = height - 15
        self.text_canvas.create_polygon(
            grip_x - 10,
            grip_y,
            grip_x,
            grip_y,
            grip_x,
            grip_y - 10,
            fill="#8F959D",
            outline="",
        )

        show_example = (
            bool(self.settings["show_example"])
            and height >= 268
            and bool(self.current_word["example"] or self.current_word["example_cn"])
        )
        available_width = max(60, width - 44)
        font_size = self._fit_word_size(
            self.current_word["japanese"],
            int(self.settings["font_size"]),
            available_width,
            height,
            show_example,
        )

        if show_example:
            word_y = 65
            example_y = max(120, height - 66)
        else:
            word_y = int(height * 0.30)
            example_y = 0

        word_item = self.text_canvas.create_text(
            width / 2,
            word_y,
            text=self.current_word["japanese"],
            fill=text_color,
            font=(self.jp_font, font_size, "bold"),
            anchor="center",
            width=available_width,
            justify="center",
        )
        word_box = self.text_canvas.bbox(word_item) or (
            0,
            word_y,
            width,
            word_y + font_size,
        )
        next_y = word_box[3] + max(7, int(font_size * 0.22))
        reading_font_size = max(9, min(16, int(font_size * 0.4)))

        if self.settings["show_reading"] and self.current_word["reading"]:
            reading_item = self.text_canvas.create_text(
                width / 2,
                next_y,
                text=self.current_word["reading"],
                fill=text_color,
                font=(self.jp_font, reading_font_size),
                anchor="n",
            )
            reading_box = self.text_canvas.bbox(reading_item)
            next_y = (reading_box[3] if reading_box else next_y + 18) + 3
        if self.romaji_visible and self.current_word["reading"]:
            romaji_item = self.text_canvas.create_text(
                width / 2,
                next_y,
                text=kana_to_romaji(self.current_word["reading"]),
                fill=text_color,
                font=(self.ui_font, max(8, min(11, int(font_size * 0.25))), "italic"),
                anchor="n",
                width=available_width,
                justify="center",
            )
            romaji_box = self.text_canvas.bbox(romaji_item)
            next_y = (romaji_box[3] if romaji_box else next_y + 16) + 7
        elif self.settings["show_reading"]:
            next_y += 5

        meaning_length = len(self.current_word["meaning"])
        if meaning_length > 48:
            meaning_cap = 9
        elif meaning_length > 36:
            meaning_cap = 10
        elif meaning_length > 26:
            meaning_cap = 12
        else:
            meaning_cap = 15
        meaning_size = max(9, min(meaning_cap, int(font_size * 0.45)))
        self.text_canvas.create_text(
            width / 2,
            next_y,
            text=self.current_word["meaning"],
            fill=text_color,
            font=(self.ui_font, meaning_size),
            anchor="n",
            width=available_width,
            justify="center",
        )

        if show_example:
            self.text_canvas.create_line(
                width * 0.28,
                example_y - 13,
                width * 0.72,
                example_y - 13,
                fill="#E7E7E4",
            )
            self.text_canvas.create_text(
                width / 2,
                example_y,
                text=self.current_word["example"],
                fill=text_color,
                font=(self.jp_font, 10),
                anchor="n" if not self.current_word["example_cn"] else "n",
                width=available_width,
                justify="center",
            )
            if self.current_word["example_cn"]:
                self.text_canvas.create_text(
                    width / 2,
                    example_y + 28,
                    text=self.current_word["example_cn"],
                    fill=text_color,
                    font=(self.ui_font, 9),
                    anchor="n",
                    width=available_width,
                    justify="center",
                )

    def _fit_word_size(
        self,
        text: str,
        requested: int,
        available_width: int,
        height: int,
        show_example: bool,
    ) -> int:
        height_cap = (height - (215 if show_example else 140)) // 2
        size = max(20, min(requested, max(20, height_cap)))
        while size > 20:
            measuring_font = tkfont.Font(
                root=self,
                family=self.jp_font,
                size=size,
                weight="bold",
            )
            if measuring_font.measure(text) <= available_width:
                break
            size -= 1
        return size

    def _on_press(self, event: tk.Event) -> None:
        zone = self._resize_zone(event)
        self.interaction = zone or "move"
        if zone:
            self.resize_start = (
                event.x_root,
                event.y_root,
                self.winfo_width(),
                self.winfo_height(),
            )
        else:
            self.drag_origin = (
                event.x_root,
                event.y_root,
                self.winfo_x(),
                self.winfo_y(),
            )
        self.was_dragged = False

    def _resize_zone(self, event: tk.Event) -> str | None:
        right = self.winfo_width() - event.x
        bottom = self.winfo_height() - event.y
        if right <= 18 and bottom <= 18:
            return "resize_se"
        if right <= 10:
            return "resize_e"
        if bottom <= 10:
            return "resize_s"
        return None

    def _on_motion(self, event: tk.Event) -> None:
        if self.interaction:
            return
        zone = self._resize_zone(event)
        if zone == "resize_e":
            cursor = "sb_h_double_arrow"
        elif zone == "resize_s":
            cursor = "sb_v_double_arrow"
        elif zone == "resize_se":
            cursor = "size_nw_se"
        else:
            cursor = "hand2"
        self.canvas.configure(cursor=cursor)
        self.text_canvas.configure(cursor=cursor)

    def _on_drag(self, event: tk.Event) -> None:
        if self.interaction and self.interaction.startswith("resize"):
            if not self.resize_start:
                return
            start_x, start_y, start_width, start_height = self.resize_start
            delta_x = event.x_root - start_x
            delta_y = event.y_root - start_y
            if abs(delta_x) > 2 or abs(delta_y) > 2:
                self.was_dragged = True
            max_width = min(1000, self.winfo_screenwidth() - self.winfo_x())
            max_height = min(700, self.winfo_screenheight() - self.winfo_y())
            if self.interaction in ("resize_e", "resize_se"):
                new_width = clamp(start_width + delta_x, 300, max(300, max_width))
            else:
                new_width = start_width
            if self.interaction in ("resize_s", "resize_se"):
                new_height = clamp(start_height + delta_y, 220, max(220, max_height))
            else:
                new_height = start_height
            self.geometry(
                f"{new_width}x{new_height}+{self.winfo_x()}+{self.winfo_y()}"
            )
            self._sync_text_geometry()
            return

        if not self.drag_origin:
            return
        start_x, start_y, window_x, window_y = self.drag_origin
        delta_x = event.x_root - start_x
        delta_y = event.y_root - start_y
        if abs(delta_x) > 3 or abs(delta_y) > 3:
            self.was_dragged = True
            self._cancel_pending_click()
        new_x = clamp(window_x + delta_x, -30, self.winfo_screenwidth() - 60)
        new_y = clamp(window_y + delta_y, 0, self.winfo_screenheight() - 50)
        self.geometry(f"+{new_x}+{new_y}")
        self._sync_text_geometry()

    def _on_release(self, event: tk.Event) -> None:
        if self.suppress_next_release:
            self.suppress_next_release = False
            self._reset_interaction()
            return
        if self.interaction and self.interaction.startswith("resize"):
            if self.was_dragged:
                self.settings["card_width"] = self.winfo_width()
                self.settings["card_height"] = self.winfo_height()
                self.settings["position_x"] = self.winfo_x()
                self.settings["position_y"] = self.winfo_y()
                save_settings(self.settings)
            self._reset_interaction()
            return
        if self.drag_origin and self.was_dragged:
            self.settings["position_x"] = self.winfo_x()
            self.settings["position_y"] = self.winfo_y()
            save_settings(self.settings)
        elif not self.was_dragged:
            if event.x >= self.winfo_width() - 44 and event.y <= 34:
                self.open_settings()
            else:
                self._cancel_pending_click()
                self.pending_click_id = self.after(420, self._perform_single_click)
        self._reset_interaction()

    def _reset_interaction(self) -> None:
        self.drag_origin = None
        self.resize_start = None
        self.interaction = None
        self.was_dragged = False

    def _perform_single_click(self) -> None:
        self.pending_click_id = None
        self.show_next_word(manual=True)

    def _cancel_pending_click(self) -> None:
        if self.pending_click_id:
            try:
                self.after_cancel(self.pending_click_id)
            except tk.TclError:
                pass
            self.pending_click_id = None

    def _on_double_click(self, _event: tk.Event) -> str:
        if not self.settings.get("double_click_romaji", True):
            self._cancel_pending_click()
            return "break"
        self._cancel_pending_click()
        self.suppress_next_release = True
        self.romaji_visible = not self.romaji_visible
        self.draw_card()
        return "break"

    def _on_wheel(self, event: tk.Event) -> None:
        if event.delta:
            self.show_next_word(manual=True)

    def _show_menu(self, event: tk.Event) -> None:
        menu = tk.Menu(
            self,
            tearoff=0,
            bg="#FBFBF9",
            fg=UI_TEXT,
            activebackground="#ECECEA",
            activeforeground=UI_TEXT,
            bd=0,
            relief="flat",
            font=(self.ui_font, 9),
        )
        menu.add_command(label="下一个单词", command=lambda: self.show_next_word(manual=True))
        menu.add_command(
            label="隐藏罗马音" if self.romaji_visible else "显示罗马音",
            command=self.toggle_romaji,
        )
        menu.add_command(
            label="继续换词" if self.paused else "暂停换词",
            command=self.toggle_pause,
        )
        menu.add_separator()
        menu.add_command(label="设置…", command=self.open_settings)
        menu.add_separator()
        menu.add_command(label="退出", command=self.exit_app)
        try:
            menu.tk_popup(event.x_root, event.y_root)
        finally:
            menu.grab_release()

    def toggle_pause(self) -> None:
        self.paused = not self.paused
        if self.paused:
            self._cancel_timer()
        else:
            self._schedule_current_interval()
        self.draw_card()

    def toggle_romaji(self) -> None:
        self.romaji_visible = not self.romaji_visible
        self.draw_card()

    def open_settings(self) -> None:
        if self.settings_dialog and self.settings_dialog.winfo_exists():
            self.settings_dialog.lift()
            self.settings_dialog.focus_force()
            return
        self.settings_dialog = SettingsDialog(self)

    def apply_settings(self, new_settings: dict) -> None:
        old_width = int(self.settings["card_width"])
        old_height = int(self.settings["card_height"])
        new_width = clamp(int(new_settings["card_width"]), 300, 1000)
        new_height = clamp(int(new_settings["card_height"]), 220, 700)
        center_x = self.winfo_x() + old_width // 2
        center_y = self.winfo_y() + old_height // 2

        self.settings = dict(new_settings)
        x = clamp(
            center_x - new_width // 2,
            -30,
            max(-30, self.winfo_screenwidth() - 60),
        )
        y = clamp(
            center_y - new_height // 2,
            0,
            max(0, self.winfo_screenheight() - 50),
        )
        self.settings["position_x"] = x
        self.settings["position_y"] = y
        save_settings(self.settings)

        self.geometry(f"{new_width}x{new_height}+{x}+{y}")
        self._sync_text_geometry()
        card_opacity = (
            clamp(int(self.settings["card_opacity_percent"]), 0, 100) / 100
        )
        text_opacity = (
            clamp(int(self.settings["text_opacity_percent"]), 10, 100) / 100
        )
        self.attributes("-alpha", card_opacity)
        self.text_window.attributes("-alpha", text_opacity)
        self.draw_card()
        self.text_window.lift()
        if not self.paused:
            self._schedule_current_interval()

    def _show_word_error(self) -> None:
        message = self.word_error or f"无法读取词库：{WORDS_PATH}"
        self.deiconify()
        messagebox.showerror(
            APP_TITLE,
            f"{message}\n\n请检查 words.csv 是否存在，且包含以下列：\n"
            "japanese, reading, meaning, example, example_cn",
            parent=self,
        )

    def exit_app(self) -> None:
        self._cancel_timer()
        self.settings["position_x"] = self.winfo_x()
        self.settings["position_y"] = self.winfo_y()
        save_settings(self.settings)
        self.destroy()


def main() -> None:
    enable_windows_dpi_awareness()
    app = JapaneseWordCardApp()
    app.mainloop()


if __name__ == "__main__":
    main()
