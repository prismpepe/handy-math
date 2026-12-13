"""Handy Math（Windows）: TeX を知らなくても、日本語で探して・表で入力して、KaTeX の数式を作る。

使い方:
    HandyMath.exe

画面は Edge の WebView2。数式の組版は、同梱の KaTeX（vendor/katex）。
部品の一覧・表から式を作る処理は mathsyms.py（画面に依存しない）。共通部品は handy_core（Handy Core）。
"""
import base64
import os
import sys
import threading

from handy_core import clipboard, dialogs, runtime

import applog
import mathsyms as S
from handy_core import mathtex
import winplace

APP_NAME = "Handy Math"
APP_VERSION = "0.1.0"
APP_TITLE = "%s v%s" % (APP_NAME, APP_VERSION)
APP_DIR = "HandyMath"
REPO_URL = "https://github.com/prismpepe/handy-math"
MAX_FILE = 2_000_000

settings = runtime.Settings(APP_DIR)
applog.configure(os.path.join(os.path.dirname(settings.path()), "HandyMath.log"), True)
_PREFS_LOCK = threading.Lock()


def resource_path(name):
    base = getattr(sys, "_MEIPASS", os.path.dirname(os.path.abspath(__file__)))
    return os.path.join(base, name)


class Api:
    def __init__(self):
        self._window = None
        self._katex = None
        self._mathlive = None
        self._mathjax = None

    def get_info(self):
        return {"name": APP_NAME, "version": APP_VERSION, "repo": REPO_URL}

    def get_notices(self):
        try:
            with open(resource_path("THIRD_PARTY_NOTICES.md"), encoding="utf-8") as f:
                return f.read()
        except OSError:
            return "THIRD_PARTY_NOTICES.md を読めませんでした。"

    def get_katex(self):
        """KaTeX（数式の組版）の本体と、フォントを埋め込んだ CSS。画面が、起動時に 1 度だけ取りに来る。"""
        if self._katex is None:
            self._katex = mathtex.katex_assets(resource_path("vendor/katex"))
        return self._katex

    def get_items(self):
        return {"items": S.items(), "categories": S.CATEGORIES, "matrix_kinds": S.MATRIX_KINDS,
                "formulas": S.formulas(), "formula_categories": S.FORMULA_CATEGORIES}

    def get_mathlive(self):
        """MathLive（式を、見た目のまま編集する部品）の本体。画面が、起動時に 1 度だけ取りに来る。"""
        if self._mathlive is None:
            with open(resource_path("vendor/mathlive.min.js"), encoding="utf-8") as f:
                self._mathlive = f.read()
        return self._mathlive

    def build_table(self, kind, rows, option=""):
        try:
            return {"tex": S.build_table(kind, rows or [], option or "")}
        except ValueError as e:
            return {"error": str(e)}

    def wrap_markdown(self, tex, mode):
        return S.wrap_markdown(str(tex), mode if mode in ("block", "inline", "fence") else "block")

    def get_prefs(self):
        return settings.load().get("prefs", {})

    def set_prefs(self, prefs):
        if isinstance(prefs, dict):
            with _PREFS_LOCK:
                data = settings.load()
                merged = dict(data.get("prefs", {}))
                merged.update({k: v for k, v in prefs.items() if isinstance(k, str) and isinstance(v, (str, int, bool))})
                data["prefs"] = merged
                settings.save(data)
            if "log" in prefs:
                applog.set_enabled(prefs["log"])
                if prefs["log"]:
                    applog.log("ログを、オンにしました")
        return True

    def log(self, msg):
        """画面（JavaScript）の記録を、ログへ書く。"""
        applog.log("画面: %s" % str(msg)[:300])
        return True

    def log_info(self):
        """ログの置き場所と、オンかどうか。"""
        return {"path": applog.path(), "on": applog.enabled()}

    def open_log_folder(self):
        p = applog.path()
        if p and os.path.isdir(os.path.dirname(p)):
            os.startfile(os.path.dirname(p))
            return True
        return False

    def copy_text(self, text):
        try:
            clipboard.set_text(str(text))
            return True
        except Exception:
            return False

    def save_text(self, name, text, kind="md"):
        kind = kind if kind in ("md", "tex", "svg") else "md"
        path = dialogs.pick_save(None, name or ("数式." + kind), kind)
        if not path:
            return {"path": ""}
        try:
            with open(path, "w", encoding="utf-8", newline="\n") as f:
                f.write(str(text))
        except OSError as e:
            return {"error": "保存できませんでした: %s" % e}
        return {"path": path}

    def save_bytes(self, kind, name, data_b64):
        """PNG 画像の保存。"""
        if kind != "png":
            return {"error": "知らない形式です"}
        try:
            data = base64.b64decode(str(data_b64), validate=True)
        except (ValueError, TypeError):
            return {"error": "画像のデータを読めませんでした"}
        if not data.startswith(b"\x89PNG\r\n\x1a\n"):
            return {"error": "PNG の画像ではありません"}
        path = dialogs.pick_save(None, name or "数式.png", "png")
        if not path:
            return {"path": ""}
        try:
            with open(path, "wb") as f:
                f.write(data)
        except OSError as e:
            return {"error": "保存できませんでした: %s" % e}
        return {"path": path}

    def get_mathjax(self):
        """MathJax（SVG・PNG の書き出し用。式をパスにした SVG を作る）。書き出すときに、画面が取りに来る。"""
        if self._mathjax is None:
            with open(resource_path("vendor/mathjax/tex-svg-full.js"), encoding="utf-8") as f:
                self._mathjax = f.read()
        return self._mathjax

    def open_text(self):
        path = dialogs.pick_data(None)
        if not path:
            return {"path": ""}
        try:
            if os.path.getsize(path) > MAX_FILE:
                return {"error": "大きすぎるファイルです（2MB まで）"}
            with open(path, "r", encoding="utf-8-sig") as f:
                return {"path": path, "text": f.read()}
        except (OSError, UnicodeDecodeError) as e:
            return {"error": "読み込めませんでした: %s" % e}

    def open_tex(self):
        """TeX のファイルを選んで、中の式の一覧を返す。式が 1 つなら、画面がそのまま読み込む。"""
        path = pick_tex(None)
        if not path:
            return {"path": ""}
        return read_tex_file(path)

    def open_external(self, url):
        return runtime.open_external(url)


def pick_tex(initial_dir=None):
    """TeX のファイル（.tex）を 1 つ選ぶ。「TeX 保存」と対になる。"""
    import ctypes
    from ctypes import wintypes
    buf = ctypes.create_unicode_buffer(32768)
    filt = ctypes.create_unicode_buffer("TeX (*.tex)\0*.tex\0テキスト (*.txt)\0*.txt\0All files (*.*)\0*.*\0\0", 256)
    ofn = dialogs.OPENFILENAMEW()
    ofn.lStructSize = ctypes.sizeof(dialogs.OPENFILENAMEW)
    ofn.hwndOwner = dialogs.user32.GetForegroundWindow()
    ofn.lpstrFilter = ctypes.cast(filt, wintypes.LPCWSTR)
    ofn.nFilterIndex = 1
    ofn.lpstrFile = ctypes.cast(buf, wintypes.LPWSTR)
    ofn.nMaxFile = len(buf)
    ofn.lpstrInitialDir = initial_dir
    ofn.lpstrTitle = "読み込む TeX のファイルを選ぶ"
    ofn.Flags = dialogs.OFN_FILEMUSTEXIST | dialogs.OFN_PATHMUSTEXIST | dialogs.OFN_EXPLORER | dialogs.OFN_NOCHANGEDIR
    if dialogs.comdlg32.GetOpenFileNameW(ctypes.byref(ofn)):
        return buf.value
    return None


def read_tex_file(path):
    """TeX のファイルを読み、式の一覧にする。{path, pieces} か {error}。文字コードは UTF-8 → CP932 の順に試す。"""
    try:
        if os.path.getsize(path) > MAX_FILE:
            return {"error": "大きすぎるファイルです（2MB まで）"}
        with open(path, "rb") as f:
            raw = f.read()
    except OSError as e:
        return {"error": "読み込めませんでした: %s" % e}
    for enc in ("utf-8-sig", "cp932"):
        try:
            text = raw.decode(enc)
            break
        except UnicodeDecodeError:
            continue
    else:
        return {"error": "文字コードを判別できませんでした（UTF-8 か Shift_JIS のファイルを選んでください）"}
    pieces = S.extract_math(text)
    if not pieces:
        return {"error": "式が見つかりませんでした（$…$・$$…$$・\\[…\\]・\\begin{align} などで書かれた式を探します）"}
    return {"path": path, "pieces": pieces}


def build_html():
    with open(resource_path("ui.html"), encoding="utf-8") as f:
        return f.read().replace("__APP_VERSION__", APP_VERSION).replace("__APP_NAME__", APP_NAME)


def main():
    runtime.set_dpi_mode()
    import webview
    geo = settings.load().get("window") or {}
    place = winplace.initial_placement(geo)
    applog.configure(applog.path(), settings.load().get("prefs", {}).get("log", True) is not False)
    applog.log("起動: %s / Python %s / %s" % (APP_TITLE, sys.version.split()[0], sys.platform))
    sys.excepthook = lambda t, v, tb: applog.log("未処理の例外: %s: %s" % (t.__name__, v))
    api = Api()
    window = webview.create_window(APP_TITLE, html=build_html(), js_api=api, min_size=(900, 560), **place)
    api._window = window
    window.events.loaded += lambda: (applog.log("画面を読み込みました"), winplace.restore(window, geo))
    window.events.closing += lambda: (applog.log("終了します"), winplace.save(window, settings))
    try:
        webview.start()
    except Exception as e:
        applog.log("webview.start が失敗: %s: %s" % (type(e).__name__, e))
        raise


if __name__ == "__main__":
    main()
