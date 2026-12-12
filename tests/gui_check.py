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


def val():
    return js("mf.value")


def settle():
    time.sleep(.5)


def item(name):
    js("Array.from(document.querySelectorAll('#items .item')).find(b => b.querySelector('.n').textContent === %r).click(); null" % name)
    settle()


def clear():
    js("document.getElementById('btnClear').click(); null")
    settle()


def cat(k):
    js('document.querySelector(\'#cats .cat[data-k="%s"]\').click(); null' % k)
    settle()


def search(q):
    js("var s = document.getElementById('search'); s.value = %r; s.dispatchEvent(new Event('input')); null" % q)
    settle()


def names():
    return js("Array.from(document.querySelectorAll('#items .n')).map(n => n.textContent)")


def drive():
    check("画面が起動する", wait("window.__ready === true"), True)
    check("式の編集欄（MathLive）が使える", wait("typeof mf.value === 'string' && typeof mf.insert === 'function'"), True)
    js("window.__copied = []; pywebview.api.copy_text = async t => { window.__copied.push(t); return true; }; null")
    bad = []
    for c in js("CATS"):
        cat(c)
        bad += js("Array.from(document.querySelectorAll('#items .item')).filter(b => !b.querySelector('.f .katex')).map(b => b.title)")
    for c in js("FCATS"):
        cat('f:' + c)
        bad += js("Array.from(document.querySelectorAll('#items .item')).filter(b => !b.querySelector('.f .katex')).map(b => b.title)")
    check("部品も公式も、すべて数式として描ける（文字のままにならない）", bad, [])
    cat('基本')
    check("「基本」に、公式（解の公式・1 次式）は混ざらない", [n for n in names() if n in ('解の公式', '1 次式', '2 次方程式の解の公式')], [])
    cat('f:代数・方程式')
    check("公式は別のメニューにある", '2 次方程式の解の公式' in names(), True)
    item('2 次方程式の解の公式')
    check("公式を押すと、式へ入る", val(), "x = \\frac{-b \\pm \\sqrt{b^2 - 4ac}}{2a}")
    clear()
    check("全部消すと、空になる", val(), '')
    # 部品と空欄
    cat('基本')
    item('分数')
    check("「分数」を押すと、空欄つきで入る", [r"\frac" in val(), js("phCount()")], [True, 2])
    check("空欄が残っていると、警告が出る", js("document.getElementById('warn').classList.contains('on')"), True)
    js("document.getElementById('btnCopyMd').click(); null"); settle()
    check("空欄が残っていると、コピーを止める", [js("window.__copied.length"), '空欄' in js("document.getElementById('status').textContent")], [0, True])
    js("mf.focus(); mf.insert('a', {format: 'latex'}); document.getElementById('btnNext').click(); null"); settle()
    js("mf.insert('b', {format: 'latex'}); null"); settle()
    check("空欄を埋めて「次の空欄へ」で進み、式が完成する", val(), r"\frac{a}{b}")
    check("完成すると、警告が消える", js("document.getElementById('warn').classList.contains('on')"), False)
    js("document.getElementById('btnCopyMd').click(); null"); settle()
    check("完成した式は、Markdown 用にコピーできる（$$ … $$）", js("window.__copied"), ["$$\n\\frac{a}{b}\n$$"])
    js("document.getElementById('mdMode').value = 'inline'; document.getElementById('mdMode').dispatchEvent(new Event('change')); document.getElementById('btnCopyMd').click(); null"); settle()
    check("形を変えると、コピーも変わる（$…$）", js("window.__copied[1]"), "$\\frac{a}{b}$")
    js("document.getElementById('btnCopy').click(); null"); settle()
    check("TeX コードのコピー", js("window.__copied[2]"), r"\frac{a}{b}")
    # 元に戻す
    clear(); item('分数'); js("mf.executeCommand('undo'); null"); settle()
    check("部品を入れたあと、元に戻せる", val(), '')
    # 選んだ部分を包む
    clear(); js("mf.value = 'x+1'; mf.executeCommand('selectAll'); null"); settle()
    item('平方根（ルート）')
    check("選んでいた部分が、部品の中に入る", val(), r"\sqrt{x+1}")
    # 検索
    search('ぶんすう')
    check("日本語で探せる（ぶんすう）", names(), ['分数'])
    search('ベイズ')
    check("公式も探せる", names(), ['ベイズの定理'])
    search('ＳＩＮ')
    check("全角・大文字でも探せる", len(names()) >= 1, True)
    search('ぜんぜんない語zzz')
    check("見つからないときは、案内が出る", js("document.querySelector('#items .none') !== null"), True)
    search('')
    check("検索を消すと、元の分類へ戻る", js("document.querySelectorAll('#cats .cat.on').length"), 1)
    # 表
    clear(); cat('tbl:matrix')
    check("表から作る: 行列の画面が開く", js("[document.getElementById('tbl').hidden, document.getElementById('palette').hidden]"), [False, True])
    js("[['a','b'],['c','d']].forEach((r, y) => r.forEach((v, x) => { var e = document.querySelector('#grid input[data-r=\"'+y+'\"][data-c=\"'+x+'\"]'); e.value = v; e.dispatchEvent(new Event('input')); })); null"); settle()
    check("表の下に、式のプレビューが出る", js("!!document.querySelector('#tblPrev .katex')"), True)
    js("document.getElementById('tblInsert').click(); null"); settle()
    check("行列が、式へ入る（編集できる行列として）", 'pmatrix' in val(), True)
    for kind, env in (('cases', 'cases'), ('aligned', 'aligned'), ('system', 'aligned'), ('augmented', 'array')):
        clear(); cat('tbl:' + kind)
        js("var e = document.querySelector('#grid input[data-r=\"0\"][data-c=\"0\"]'); e.value = 'x'; e.dispatchEvent(new Event('input')); var f = document.querySelector('#grid input[data-r=\"0\"][data-c=\"1\"]'); if (f) { f.value = '= 1'; f.dispatchEvent(new Event('input')); } null"); settle()
        js("document.getElementById('tblInsert').click(); null"); settle()
        check("%s が、式へ入る" % kind, env in val(), True)
    js("""(function(){ var e = document.querySelector('#grid input[data-r="0"][data-c="0"]'); var dt = new DataTransfer(); dt.setData('text', '1\t2\t3\\n4\t5\t6');
      e.dispatchEvent(new ClipboardEvent('paste', {clipboardData: dt, bubbles: true, cancelable: true})); })(); null""")
    # コード欄は、直接直せる（式と、相互に反映）
    clear()
    js("var c = document.getElementById('codeView'); c.value = '\\\\frac{1}{2}'; c.dispatchEvent(new Event('input')); null"); settle()
    check("TeX のコード欄を直すと、式へ反映される", val(), r"\frac{1}{2}")
    js("mf.focus(); mf.executeCommand('selectAll'); mf.insert('x^2', {format: 'latex'}); null"); settle()
    check("式を直すと、コード欄も変わる", js("document.getElementById('codeView').value"), "x^2")
    check("コード欄は、読み取り専用ではない", js("document.getElementById('codeView').readOnly"), False)
    check("書き出しボタンの並び: 形 → Markdown 用にコピー → .md 保存 → TeX コードをコピー → TeX 保存",
          js("Array.from(document.querySelectorAll('.bar button, .bar select')).map(e => e.id)"), ['mdMode', 'btnCopyMd', 'btnSave', 'btnCopy', 'btnSaveTex'])
    check("青いボタンは、書き出しの欄に無い", js("document.querySelectorAll('.bar button.primary').length"), 0)
    check("「TeX 読み込み」と「全部消す」は、式の欄の右上にある", js("Array.from(document.querySelectorAll('#rhead button')).map(e => e.id)"), ['btnLoad', 'btnClear'])
    check("書き出しの欄に、見出し（Markdown Editor へ・TeX）は無い", js("document.querySelectorAll('.bar .gl').length"), 0)
    # TeX から読み込む
    clear()
    js("document.getElementById('btnLoad').click(); document.getElementById('loadText').value = '$$ x^2 + 1 $$'; document.getElementById('dlgLoad').close('ok'); null"); settle()
    check("TeX（$$ … $$）から読み込める", val(), "x^2 + 1")
    # 下書き
    time.sleep(1.2)
    check("入力中の式が、下書きとして保存される", api.get_prefs().get('draft'), 'x^2 + 1')
    print('RESULT %d / %d' % (sum(results), len(results)), flush=True)
    w.destroy()


threading.Thread(target=drive, daemon=True).start()
webview.start()
