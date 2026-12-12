"""実際の画面（Edge WebView2 と KaTeX）で、数式の入力と表示を確かめる。

    ..\HandyDiagram\.venv\Scripts\python tests\gui_check.py

設定の置き場所は一時フォルダーへ向ける（利用者の設定を書き換えない）。
"""
import os
import sys
import tempfile
import threading
import time

sys.path.insert(0, '.')
os.environ['APPDATA'] = tempfile.mkdtemp(prefix='hm_appdata_')
import webview
import handy_math as app
import handy_core.nodialog  # noqa: F401  OS のダイアログを出さない

api = app.Api()
w = webview.create_window('t', html=app.build_html(), js_api=api, width=1280, height=820, x=20, y=20)
api._window = w
results = []


def js(code):
    return w.evaluate_js(code)


def check(name, got, want):
    ok = got == want
    results.append(ok)
    print(('OK ' if ok else 'NG ') + name + ('' if ok else '\n    実際: %r\n    期待: %r' % (got, want)), flush=True)


def wait(code, timeout=30):
    t = time.time()
    while time.time() - t < timeout:
        try:
            if js(code):
                return True
        except Exception:
            pass
        time.sleep(.2)
    return False


def code():
    return js("document.getElementById('code').value")


def sel():
    return js("[document.getElementById('code').selectionStart, document.getElementById('code').selectionEnd]")


def settle():
    time.sleep(.5)


def item(name):
    js("Array.from(document.querySelectorAll('#items .item')).find(b => b.querySelector('.n').textContent === %r).click(); null" % name)
    settle()


def clear():
    js("document.getElementById('btnClear').click(); null")
    settle()


def type_text(t):
    js("document.getElementById('code').focus(); document.execCommand('insertText', false, %r); null" % t)


def tab_key(shift=False):
    js("document.getElementById('code').dispatchEvent(new KeyboardEvent('keydown', {key: 'Tab', shiftKey: %s, bubbles: true, cancelable: true})); null" % ('true' if shift else 'false'))


def drive():
    check("画面が起動する", wait("window.__ready === true"), True)
    check("基本の部品が並ぶ", js("document.querySelectorAll('#items .item').length") > 5, True)
    bad = []
    for c in js("CATS"):
        js('document.querySelector(\'#cats .cat[data-k="%s"]\').click(); null' % c); time.sleep(.3)
        bad += js("Array.from(document.querySelectorAll('#items .item')).filter(b => !b.querySelector('.f .katex')).map(b => b.title)")
    js("document.querySelector('#cats .cat[data-k=\"基本\"]').click(); null"); settle()
    check("全分類の、すべての部品の絵が、数式として描ける（文字のままにならない）", bad, [])
    check("部品に、数式の絵（KaTeX）が付く", js("document.querySelectorAll('#items .item .katex').length") > 5, True)
    # 分数
    item('分数')
    check("「分数」を押すと、ひな形が入る", code(), r"\frac{□}{□}")
    check("最初の □ が選ばれている", sel(), [6, 7])
    check("プレビューに数式が出る", wait("!!document.querySelector('#preview .katex')"), True)
    check("□ が残っていると知らせる", js("document.getElementById('status').textContent").startswith("□ が 2 か所"), True)
    tab_key()
    check("Tab で、次の □ へ移る", sel(), [9, 10])
    tab_key()
    check("最後の □ から Tab で、最初へ戻る", sel(), [6, 7])
    tab_key(True)
    check("Shift+Tab で、前の □ へ戻る", sel(), [9, 10])
    # 打ち込み
    js("document.getElementById('code').setSelectionRange(6, 7); null")
    type_text('a'); tab_key(); type_text('b'); settle()
    check("□ へ打ち込んで、式が完成する", code(), r"\frac{a}{b}")
    check("完成すると、残りの □ の知らせが消える", js("document.getElementById('status').textContent"), '')
    # 元に戻す
    clear(); item('分数'); js("document.execCommand('undo'); null"); settle()
    check("部品を入れたあと、Ctrl+Z で元に戻る", code(), '')
    # 選んだ文字を包む
    clear(); type_text('x+1'); js("document.getElementById('code').select(); null")
    item('平方根（ルート）')
    check("選んでいた文字が、最初の □ に入る", code(), r"\sqrt{x+1}")
    # 検索
    js("var s = document.getElementById('search'); s.value = 'ぶんすう'; s.dispatchEvent(new Event('input')); null"); settle()
    check("日本語で探せる（ぶんすう → 分数）", js("Array.from(document.querySelectorAll('#items .n')).map(n => n.textContent)"), ['分数'])
    js("var s = document.getElementById('search'); s.value = 'ＳＩＮ'; s.dispatchEvent(new Event('input')); null"); settle()
    check("全角・大文字でも探せる", js("document.querySelectorAll('#items .item').length") >= 1, True)
    js("var s = document.getElementById('search'); s.value = 'ぜんぜんない語zzz'; s.dispatchEvent(new Event('input')); null"); settle()
    check("見つからないときは、案内が出る", js("document.querySelector('#items .none') !== null"), True)
    js("var s = document.getElementById('search'); s.value = ''; s.dispatchEvent(new Event('input')); null"); settle()
    check("検索を消すと、分類の一覧へ戻る", js("document.querySelectorAll('#cats .cat.on').length"), 1)
    # 誤り
    clear(); type_text(r'\frac{'); settle()
    check("書き方の誤りは、赤い文で知らせる", js("document.getElementById('err').textContent").startswith('数式を描けません'), True)
    # ギリシャ文字
    js("document.querySelector('#cats .cat[data-k=\"ギリシャ文字\"]').click(); null"); settle()
    check("ギリシャ文字の分類を開ける", js("document.querySelectorAll('#items .item').length"), 33)
    # 表
    clear()
    js("document.querySelector('#cats .cat[data-k=\"tbl:matrix\"]').click(); null"); settle()
    check("表で入れる: 行列の画面が開く", js("[document.getElementById('tbl').hidden, document.getElementById('palette').hidden]"), [False, True])
    check("3 × 3 の表が出る", js("document.querySelectorAll('#grid input').length"), 9)
    js("var i = document.querySelectorAll('#grid input'); [['a','b'],['c','d']].forEach((r, y) => r.forEach((v, x) => { var e = document.querySelector('#grid input[data-r=\"'+y+'\"][data-c=\"'+x+'\"]'); e.value = v; e.dispatchEvent(new Event('input')); })); null"); settle()
    check("表の下に、式のプレビューが出る", js("!!document.querySelector('#tblPrev .katex')"), True)
    js("document.getElementById('tblInsert').click(); null"); settle()
    check("行列が入力欄へ入る（空の行・列は落ちる）", code(), "\\begin{pmatrix}\n  a & b \\\\\n  c & d\n\\end{pmatrix}")
    check("行列がプレビューに出る", wait("!!document.querySelector('#preview .katex .mtable')"), True)
    # 場合分け
    js("document.querySelector('#cats .cat[data-k=\"tbl:cases\"]').click(); null"); settle()
    check("場合分けは 2 列の固定", js("[document.querySelectorAll('#grid input').length, document.getElementById('tblCols').disabled]"), [6, True])
    # 貼り付け（Excel の表）
    js("""(function(){ var e = document.querySelector('#grid input[data-r="0"][data-c="0"]'); var dt = new DataTransfer(); dt.setData('text', 'x\\tx>=0\\n-x\\tx<0');
      e.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); })(); null"""); settle()
    check("Excel の表を貼り付けられる", js("Array.from(document.querySelectorAll('#grid input')).slice(0, 4).map(i => i.value)"), ['x', 'x>=0', '-x', 'x<0'])
    # 保存される下書き
    clear(); type_text('E=mc^2'); time.sleep(1.2)
    check("入力中の式が、下書きとして保存される", api.get_prefs().get('draft'), 'E=mc^2')
    print('RESULT %d / %d' % (sum(results), len(results)), flush=True)
    w.destroy()


threading.Thread(target=drive, daemon=True).start()
webview.start()
