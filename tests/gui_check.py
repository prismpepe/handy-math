"""実際の画面（Edge WebView2 と KaTeX）で、数式の入力と表示を確かめる。

    ..\HandyDiagram\.venv\Scripts\python tests\gui_check.py

設定の置き場所は一時フォルダーへ向ける（利用者の設定を書き換えない）。
"""
import json as _json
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
    sel = '#cats .cat[data-k=fav]' if k == 'fav' else '#tabs .tab[data-k="%s"]' % k
    js("document.querySelector('%s').click(); null" % sel)
    settle()


def search(q):
    js("var s = document.getElementById('tabSearch'); s.value = %r; s.dispatchEvent(new Event('input')); null" % q)
    settle()


def names():
    return js("Array.from(document.querySelectorAll('#items .n')).map(n => n.textContent)")


def drive():
    check("画面が起動する", wait("window.__ready === true"), True)
    check("式の編集欄（MathLive）が使える", wait("typeof mf.value === 'string' && typeof mf.insert === 'function'"), True)
    js("window.__copied = []; pywebview.api.copy_text = async t => { window.__copied.push(t); return true; }; null")
    check("ヘッダー: カテゴリーのタブ → 検索欄 → ⓘ の順（Chart・Diagram と同じ並び）", js("Array.from(document.getElementById('toolbar').children).map(e => e.id || e.tagName)"), ['cats', 'tabSearch', 'SPAN', 'btnAbout', 'tabs'])
    check("ヘッダー: カテゴリーのタブは 4 つ（「★ よく使う」は最後）", js("Array.from(document.querySelectorAll('#cats .cat')).map(b => b.dataset.g)"), ['部品', '公式・例', '表から作る', '★ よく使う'])
    check("ヘッダー: 下の枠には、選んだカテゴリーの中身だけが並ぶ", js("Array.from(document.querySelectorAll('#tabs .grp:not([hidden]) .tab')).map(b => b.textContent).slice(0, 3)"), ['基本', '総和・積分・極限', '括弧'])
    check("ヘッダー: 画面内にタイトル行（Handy Math の見出し）は無い", js("document.querySelectorAll('#toolbar h1').length"), 0)
    check("ヘッダー: 検索欄の幅は、Chart・Diagram と同じ 130px", js("Math.round(document.getElementById('tabSearch').getBoundingClientRect().width)"), 130)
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
    js("window.__w = null; (async () => { const bad = []; for (const it of ITEMS) { const total = (it.tex.match(/□/g) || []).length; if (total < 1 || ROOT_HEAD.test(it.tex)) continue; for (const shift of [false, true]) { mf.value = 'x+1'; mf.executeCommand('selectAll'); insertTex(it.tex, shift ? 'last' : it.into); const n = shift ? total : it.into; let i = 0; const want = it.tex.replace(/□/g, () => { i++; return i === n ? 'X' : '\\\\placeholder{}'; }); const got = mf.value.replace('x+1', 'X'); if (got.replace(/\\s/g, '') !== want.split('boldsymbol').join('bm').replace(/\\s/g, '')) bad.push(it.name + (shift ? ' (Shift)' : '') + ': ' + got + ' / ' + want); } } window.__w = bad; })(); null")
    wait("window.__w !== null", 60)
    check("全部品で、選んだ部分が、既定では本体の □、Shift を押すと最後の □ に入る", js("window.__w"), [])
    clear(); item('日本語の文字'); item('分数'); settle()
    check("直前が「日本語の文字」でも、次の部品は文字にならず、数式として入る", 'textbackslash' not in js("mf.value"), True)
    clear(); js("mf.value = 'x+1'; mf.executeCommand('selectAll'); null"); settle(); item('分数')
    check("分数: 選んだ部分は分子に入る", val(), r"\frac{x+1}{\placeholder{}}")
    clear(); js("mf.value = 'x+1'; mf.executeCommand('selectAll'); null"); settle(); item('n 乗根')
    check("n 乗根: 選んだ部分は、ルートの中に入る", val(), r"\sqrt[\placeholder{}]{x+1}")
    check("画面に「入れる場所」を選ぶ項目は無い", js("[!!document.getElementById('selTo'), !!document.getElementById('selInfo')]"), [False, False])
    # 部品を入れた直後（空の □ が選ばれている）でも、そのまま部品に置き換わる
    clear(); item('n 乗根'); item('分数'); settle()
    check("空の □ が選ばれているときは、その □ が部品に置き換わる", js("mf.value.replace(/\\s/g, '')"), r"\sqrt[\frac{\placeholder{}}{\placeholder{}}]{\placeholder{}}")
    ev = js("(() => { const it = document.querySelector('#items .item'); const e = new MouseEvent('mousedown', {bubbles: true, cancelable: true}); it.dispatchEvent(e); return e.defaultPrevented; })()")
    check("部品のボタンを押しても、式から焦点が外れない（選択が残る）", ev, True)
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
    check("検索を消すと、元の分類へ戻る", js("[document.querySelectorAll('#cats .cat.on').length, document.querySelectorAll('#tabs .tab.on').length]"), [1, 1])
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
    check("書き出しボタンの並び: 形 → Markdown 用にコピー → .md 保存 → TeX コードをコピー → TeX 保存 → SVG → PNG の倍率 → 透明 → PNG",
          js("Array.from(document.querySelectorAll('.bar button, .bar select')).map(e => e.id)"), ['mdMode', 'btnCopyMd', 'btnSave', 'btnCopy', 'btnSaveTex', 'btnSaveSvg', 'pngScale', 'btnSavePng'])
    check("青いボタンは、書き出しの欄に無い", js("document.querySelectorAll('.bar button.primary').length"), 0)
    check("「TeX 読み込み」と「全部消す」は、式の欄の右上にある（保存の欄には置かない）", js("Array.from(document.querySelectorAll('#rhead button')).map(e => e.id)"), ['btnLoad', 'btnClear'])
    check("書き出しの欄に、見出し（Markdown Editor へ・TeX）は無い", js("document.querySelectorAll('.bar .gl').length"), 0)
    # よく使う
    def favs():
        return js("favs")
    def star(name):
        js("Array.from(document.querySelectorAll('#items .cardw')).find(w => w.dataset.name === %r).querySelector('.star').click(); null" % name); time.sleep(.6)
    cat('基本')
    check("「★ よく使う」は、最初は空", [favs(), js("document.querySelector('#cats .cat[data-k=fav]').textContent")], [[], '★ よく使う（0）'])
    star('分数'); star('平方根（ルート）')
    check("☆ を押すと、よく使うへ入り、保存される", [favs(), api.get_prefs().get('favs')], [['分数', '平方根（ルート）'], '分数\n平方根（ルート）'])
    check("入れた部品の印が ★ になる", js("Array.from(document.querySelectorAll('#items .star.on')).map(b => b.dataset.name)"), ['分数', '平方根（ルート）'])
    check("タブに個数が出る", js("document.querySelector('#cats .cat[data-k=fav]').textContent"), '★ よく使う（2）')
    cat('fav')
    check("「よく使う」を開くと、入れた順に並ぶ", names(), ['分数', '平方根（ルート）'])
    clear(); item('平方根（ルート）')
    check("「よく使う」の部品も、式へ入る", r"\sqrt" in val(), True)
    js("moveFav('平方根（ルート）', '分数'); null"); time.sleep(.8)
    check("並べ替えると、順番が保存される", [names(), api.get_prefs().get('favs')], [['平方根（ルート）', '分数'], '平方根（ルート）\n分数'])
    js("""(function(){ var ws = document.querySelectorAll('#items .cardw'); var dt = new DataTransfer();
      ws[1].dispatchEvent(new DragEvent('dragstart', {dataTransfer: dt, bubbles: true})); ws[0].dispatchEvent(new DragEvent('drop', {dataTransfer: dt, bubbles: true, cancelable: true})); })(); null"""); time.sleep(.8)
    check("ドラッグで並べ替えられる", names(), ['分数', '平方根（ルート）'])
    star('分数')
    check("★ を押すと、よく使うから外れ、一覧からも消える", [favs(), names()], [['平方根（ルート）'], ['平方根（ルート）']])
    star('平方根（ルート）')
    check("全部外すと、案内が出る", js("document.querySelector('#items .none') !== null"), True)
    # 上限
    api.set_prefs({'favs': '\n'.join(js("ITEMS.slice(0, 30).map(i => i.name)"))}); js("syncFavs(); null"); time.sleep(.6)
    check("30 個まで入る", len(favs()), 30)
    cat(js('ITEMS[30].cat')); star(js('ITEMS[30].name'))
    check("30 個を超えると、入れられない（理由を知らせる）", [len(favs()), '30 個まで' in js("document.getElementById('status').textContent")], [30, True])
    # 複数のウィンドウ
    api.set_prefs({'favs': '階乗\nなんでもない名前'}); js("window.dispatchEvent(new Event('focus')); null"); time.sleep(.8)
    check("前面に戻ると、ほかのウィンドウの変更を取り込む（知らない名前は捨てる）", favs(), ['階乗'])
    api.set_prefs({'favs': '階乗'})
    js("favEdit(f => { f.push('絶対値'); }); null"); time.sleep(.8)
    api.set_prefs({'favs': '階乗\nノルム'})
    js("toggleFav('二項係数（組合せ）'); null"); time.sleep(.8)
    check("変更の前に最新を読み直すので、ほかのウィンドウの追加を消さない", api.get_prefs().get('favs'), '階乗\nノルム\n二項係数（組合せ）')
    search('ぶんすう')
    check("検索結果にも ☆ が付く", js("document.querySelectorAll('#items .star').length"), 1)
    search('')
    api.set_prefs({'favs': ''}); js("syncFavs(); null"); time.sleep(.5)
    # TeX のファイル（.tex）から読み込む（ファイルの選択は、画面の外。ここでは、選んだあとの流れを確かめる）
    clear()
    js("pywebview.api.open_tex = async () => ({ path: 'C:\\\\x\\\\a.tex', pieces: [{ tex: 'x^2 + 1', kind: 'whole', preview: 'x^2 + 1' }] }); null")
    js("document.getElementById('btnLoad').click(); null"); settle()
    check("TeX ファイルの式が 1 つなら、そのまま読み込む（選ぶ窓は出ない）", [val(), js("document.getElementById('dlgLoad').open")], ["x^2 + 1", False])
    check("読み込んだファイル名を、状態欄に出す", "a.tex" in js("document.getElementById('status').textContent"), True)
    clear()
    js("pywebview.api.open_tex = async () => ({ path: 'C:\\\\x\\\\b.tex', pieces: [{ tex: 'a+b', kind: 'inline', preview: 'a+b' }, { tex: '\\\\frac{1}{2}', kind: 'display', preview: 'frac' }, { tex: 'z', kind: 'display', preview: 'z' }] }); null")
    js("document.getElementById('btnLoad').click(); null"); settle()
    check("式が複数あるときは、選ぶ窓が出て、一覧に並ぶ", [js("document.getElementById('dlgLoad').open"), js("document.getElementById('loadList').options.length")], [True, 3])
    js("var l = document.getElementById('loadList'); l.selectedIndex = 1; document.getElementById('dlgLoad').close('ok'); null"); settle()
    check("選んだ式が読み込まれる", val(), "\\frac{1}{2}")
    js("pywebview.api.open_tex = async () => ({ path: '' }); null"); clear()
    js("document.getElementById('btnLoad').click(); null"); settle()
    check("ファイルを選ばなければ、何も起きない", [val(), js("document.getElementById('dlgLoad').open")], ["", False])
    js("pywebview.api.open_tex = async () => ({ error: '式が見つかりませんでした' }); null")
    js("document.getElementById('btnLoad').click(); null"); settle()
    check("式の無いファイルは、理由を出して、式は変えない", [val(), js("document.getElementById('status').className")], ["", "warn"])
    # 複数行の部品（align など）
    clear(); cat('複数行')
    mnames = js("Array.from(document.querySelectorAll('#items .item .n')).map(e => e.textContent)")
    check("「複数行」の分類に、align・gather・multline・equation・aligned などが並ぶ", [len(mnames), any('align・番号つき' in n for n in mnames), any('equation' in n for n in mnames), any('multline' in n for n in mnames)], [12, True, True, True])
    check("「複数行」の部品は、すべて描ける（描けないときは、TeX の文字が出る）", js("Array.from(document.querySelectorAll('#items .item')).filter(b => !b.querySelector('.katex')).length"), 0)
    check("部品の見本には、式番号（(1)(2)…）が出ない", js("document.querySelectorAll('#items .eqn-num, #items .tag').length"), 0)
    item("等号をそろえて並べる（align・番号つき）")
    check("空の欄へ align を入れると、4 つの空欄が並ぶ", [val().startswith("\\begin{align}"), js("phCount()")], [True, 4])
    cat('基本'); item("分数"); cat('複数行')
    check("align の空欄へ、ほかの部品も入る", [val().startswith("\\begin{align}"), "\\frac" in val()], [True, True])
    item("中央にそろえて並べる（gather・番号つき）")
    check("すでに複数行のとき、別の環境を押すと、環境だけが替わる（行は残る）", [val().startswith("\\begin{gather}"), "\\frac" in val(), "&" in val()], [True, True, False])
    item("中央にそろえて並べる（gather・番号つき）")
    check("同じ環境をもう一度押しても、何も壊れない", [val().startswith("\\begin{gather}"), "すでに" in js("document.getElementById('status').textContent")], [True, True])
    clear(); js("mf.value = 'x+1'; null"); settle()
    item("等号をそろえて並べる（align*・番号なし）")
    check("ふつうの式があるとき align を押すと、式は消えず、最初のセルへ入る", [val().startswith("\\begin{align*}"), "x+1" in val(), js("phCount()")], [True, True, 3])
    clear(); js("mf.value = %s; mf.focus(); mf.executeCommand('moveToMathfieldEnd'); null" % _json.dumps("\\begin{align}x&=1\\\\y&=2\\end{align}")); settle()
    js("mf.executeCommand('moveToMathfieldStart'); null"); settle()                                # 先頭の行にカーソルがあっても、同じ結果になる
    js("addRow(); null"); settle()
    check("align の行追加は、「□ = □」の形の行になり、カーソルは 1 列目", [js("mf.value.replace(/\\s/g, '')"), js("phCount()")], ["\\begin{align}x&=1\\\\y&=2\\\\\\placeholder{}&=\\placeholder{}\\end{align}", 2])
    js("mf.insert('W', { format: 'latex' }); null"); settle()
    check("追加した行へ打つと、1 列目に入る", "W&=" in js("mf.value.replace(/\\s/g, '')"), True)
    # Ctrl+Enter の行追加は、複数行の部品のすべてで、同じ作法になる（Ctrl+Enter の押下そのものを送る）
    ctrl_enter = "mf.dispatchEvent(new KeyboardEvent('keydown', { key: 'Enter', ctrlKey: true, bubbles: true, composed: true, cancelable: true })); null"
    for n in mnames:
        clear(); item(n); js("mf.insert('Q', { format: 'latex' }); null"); settle()
        rows0 = js("mf.value.split('\\\\\\\\').length")
        js(ctrl_enter); settle()
        rows1 = js("mf.value.split('\\\\\\\\').length")
        js("mf.insert('W', { format: 'latex' }); null"); settle()
        v = js("mf.value"); last = v.split('\\\\')[-1]
        if 'equation' in n:
            check("Ctrl+Enter：%s は、□ 1 つの行を足し（gather へ替わる）、足した行へカーソルが入る" % n, [rows1 - rows0, v.replace(' ', '').endswith('\\\\W\\end{gather}'), v.startswith('\\begin{gather}')], [1, True, True])
        else:
            check("Ctrl+Enter：%s は、行を 1 つ足し、最初の入力欄にカーソルが入る" % n, [rows1 - rows0, last.lstrip().startswith('W') or ('&' in last and 'W' in last), v.count('Q'), 'placeholder' in v], [1, True, 1, True])
    # 足される行は、部品の見本（サムネイル）の最終行と、同じ形になる（列の数と、等号の有無）
    import mathsyms
    def shape(row):
        return (row.count('&'), '=' in row)
    for n in mnames:
        tex = [t for (c, nm, kw, t) in mathsyms.ITEMS if nm == n][0]
        rows = tex.split('\\\\')
        want = shape(rows[-1].split('\\end{')[0])
        clear(); item(n); js("mf.insert('Q', { format: 'latex' }); null"); settle(); js(ctrl_enter); settle()
        added = js("mf.value").split('\\\\')[-1].split('\\end{')[0]
        check("見本と同じ形の行が足される：%s" % n, shape(added), want)
    clear(); js("mf.value = 'x^2'; mf.focus(); null"); settle(); js(ctrl_enter); settle()
    check("Ctrl+Enter：表の外では、式を変えない", val(), "x^2")
    clear(); item("等号をそろえて並べる（align*・番号なし）")
    for _ in range(16): js(ctrl_enter)
    settle()
    check("行を何行足しても、式の欄からはみ出さない（欄の中でスクロールする）", js("(() => { const a = mf.getBoundingClientRect(), b = document.getElementById('howto').getBoundingClientRect(); return [a.bottom <= b.top + 1, mf.scrollHeight > mf.clientHeight]; })()"), [True, True])
    # 変数名や英単語が、途中で記号に化けない（History の or、Points の int など）
    bad = []
    for word in ['History', 'Annual', 'Property', 'Tariff', 'Points', 'Summary', 'Limit', 'Logic', 'Sometimes', 'Notice', 'Android']:
        clear(); js("mf.focus(); null")
        for ch in word: js("mf.executeCommand(['insert', %s]); null" % _json.dumps(ch))
        if val() != word: bad.append((word, val()))
    check("英単語を打っても、途中で記号に変わらない", bad, [])
    clear(); item("番号つきの 1 行の式（equation）"); js("mf.insert('x^2+1=5', { format: 'latex' }); null"); settle(); js(ctrl_enter); settle()
    check("入力済みの 1 行の式から行を足すと、式はそのまま残り、足す行は □ だけ（等号は付かない）", js("mf.value.replace(/\\s/g, '')"), "\\begin{gather}x^2+1=5\\\\\\placeholder{}\\end{gather}")
    # 入力して消した欄は、□ に戻らず、空の入力欄になる。空欄と同じに警告し、出力を止める
    for tex_, pos_ in [('x^{2}', 3), ('a_{1}', 3), ('\\sqrt{5}', 2), ('\\frac{1}{2}', 2), ('\\frac{1}{2}', 4)]:
        clear(); js("setMath(%s); mf.focus(); mf.position = %d; mf.executeCommand('deleteBackward'); null" % (_json.dumps(tex_), pos_)); settle()
        check("消して空になった入力欄を、空欄と同じに警告する：%s（位置 %d）" % (tex_, pos_), [js("holeCount()"), js("document.getElementById('warn').classList.contains('on')"), js("ready('コピー')")], [1, True, None])
    clear(); js("setMath('\\\\frac{1}{2}'); mf.focus(); mf.position = 2; mf.executeCommand('deleteBackward'); null"); settle()
    js("document.getElementById('btnNext').click(); null"); settle()
    js("mf.insert('7', { format: 'latex' }); null"); settle()
    check("「次の空欄へ」は、空になった入力欄へ移る（□ が無くても）", [val(), js("holeCount()")], ["\\frac72", 0])
    for label_, tex_ in [("split の左の空セル", "\\begin{split}a & =b\\\\ & =c\\end{split}"), ("array の空セル", "\\begin{array}{cc}a & \\\\ & d\\end{array}"), ("{}^{14}C", "{}^{14}C")]:
        clear(); js("setMath(%s); null" % _json.dumps(tex_)); settle()
        check("意図して空にした欄は、警告しない：%s" % label_, js("holeCount()"), 0)
    # 「次の空欄へ」は、カーソルがどこにあっても、空欄（□ または空の入力欄）へ入る
    bad = []
    for tex_ in ['\\sqrt[\\placeholder{}]{2}', '\\frac{\\placeholder{}}{\\placeholder{}}', '\\frac{}{2}+x', 'x^{}+\\placeholder{}', '\\sqrt[3]{}', 'a+\\frac{1}{}+b',
                 '\\begin{align}x &= \\placeholder{} \\\\ \\placeholder{} &= 1\\end{align}', '\\sqrt{\\frac{}{\\placeholder{}}}']:
        clear(); js("setMath(%s); null" % _json.dumps(tex_)); settle()
        last = js("mf.lastOffset")
        for pos_ in range(last + 1):
            js("setMath(%s); mf.focus(); mf.position = %d; null" % (_json.dumps(tex_), pos_)); settle()
            n0 = js("holeCount()")
            js("document.getElementById('btnNext').click(); null"); settle()
            js("mf.insert('Z', { format: 'latex' }); null"); settle()
            if js("holeCount()") != n0 - 1: bad.append((tex_, pos_, val()))
    check("「次の空欄へ」は、どの位置のカーソルからでも、空欄へ入る", bad, [])
    # 全部品について、先頭と末尾のカーソル位置から「次の空欄へ」を押すと、空欄へ入る
    bad = []
    allnames = [t[1] for t in __import__('mathsyms').ITEMS]
    for nm_ in allnames:
        tex_ = [t[3] for t in __import__('mathsyms').ITEMS if t[1] == nm_][0]
        for where_ in ('start', 'end'):
            clear(); js("setMath(%s); null" % _json.dumps(tex_.replace('□', '\\placeholder{}'))); settle()
            n0 = js("holeCount()")
            if n0 == 0: continue
            js("mf.focus(); mf.executeCommand(%s); null" % _json.dumps('moveToMathfieldStart' if where_ == 'start' else 'moveToMathfieldEnd')); settle()
            js("document.getElementById('btnNext').click(); null"); settle()
            js("mf.insert('Z', { format: 'latex' }); null"); settle()
            if js("holeCount()") != n0 - 1: bad.append((nm_, where_, val()))
    check("全部品で、「次の空欄へ」が空欄へ入る（先頭・末尾のカーソルから）", bad, [])
    clear(); item("式の中の等号そろえ（aligned）")
    check("aligned は、式の途中へ入る環境として入る", [val().startswith("\\begin{aligned}"), js("phCount()")], [True, 4])
    clear(); item("番号つきの 1 行の式（equation）")
    check("equation（番号つきの 1 行）は、空欄 1 つの環境として入る", [val().startswith("\\begin{align}"), js("phCount()")], [True, 1])
    clear(); item("場合分け（cases）"); item("配列（array）")
    check("cases・array も入る", ["\\begin{cases}" in val(), "\\begin{array}" in val()], [True, True])
    # 貼り付けた TeX の環境（MathLive が読めないものは、align にする）
    clear()
    js("(() => { const c = document.getElementById('codeView'); c.value = %s; c.dispatchEvent(new Event('input', { bubbles: true })); })()" % _json.dumps("\\begin{equation}\na = b\n\\end{equation}")); settle()
    check("equation を貼ると、align（1 行）に置き換わり、中身は壊れない", [val().startswith("\\begin{align}"), "a=b" in val().replace(' ', '') or "a =b" in val()], [True, True])
    check("置き換えたことを、状態欄で知らせる", "equation" in js("document.getElementById('status').textContent"), True)
    clear()
    js("(() => { const c = document.getElementById('codeView'); c.value = %s; c.dispatchEvent(new Event('input', { bubbles: true })); })()" % _json.dumps("\\begin{alignat}{2} a &= b \\\\ c &= d \\end{alignat}")); settle()
    check("alignat を貼ると、align に置き換わる", [val().startswith("\\begin{align}"), "{2}" in val()], [True, False])
    clear()
    js("(() => { const c = document.getElementById('codeView'); c.value = %s; c.dispatchEvent(new Event('input', { bubbles: true })); })()" % _json.dumps("\\[ x^2 \\]")); settle()
    check("\\[ … \\] で囲んで貼っても、囲みは外れる", val(), "x^2")
    clear(); js("mf.value = %s; null" % _json.dumps("\\begin{align}a&=b\\\\c&=d\\end{align}")); settle()
    js("mf.executeCommand('selectAll'); mf.executeCommand('deleteBackward'); null"); settle()
    check("複数行の中身を全部消した式は、空と同じ扱い（出力しない）", js("ready('コピー')"), None)
    clear(); js("mf.value = %s; null" % _json.dumps("\\begin{align}a&=b\\\\c&=d\\end{align}")); settle()
    clear(); js("document.getElementById('mdMode').value = 'inline'; null")
    js("mf.value = %s; onChange(); null" % _json.dumps("\\begin{align}a&=b\\\\c&=d\\end{align}")); settle()
    check("複数行の式では、「$…$」の項目が選べなくなり、「$$ … $$」へ替わる", [js("document.querySelector('#mdMode option[value=inline]').disabled"), js("document.getElementById('mdMode').value")], [True, 'block'])
    js("window.__copied = []; document.getElementById('btnCopyMd').click(); null"); settle()
    check("複数行の式は、$$ … $$ で出る", js("window.__copied[0].startsWith('$$')"), True)
    js("document.getElementById('mdMode').value = 'fence'; window.__copied = []; document.getElementById('btnCopyMd').click(); null"); settle()
    check("複数行の式も、```math で出せる", js("window.__copied[0].startsWith('```math')"), True)
    js("document.getElementById('mdMode').value = 'inline'; null"); clear(); js("mf.value = 'x'; onChange(); null"); settle()
    check("単行の式に戻ると、「$…$」が選べる", js("document.querySelector('#mdMode option[value=inline]').disabled"), False)
    js("document.getElementById('mdMode').value = 'block'; null")
    clear()
    # 下書き
    js("mf.value = 'x^2 + 1'; onChange(); null")
    time.sleep(1.2)
    check("入力中の式が、下書きとして保存される", api.get_prefs().get('draft'), 'x^2 + 1')
    # 画像の書き出し（SVG・PNG）
    clear(); js("mf.value = %r; null" % r"x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}"); settle()
    js("window.__r = null; makeSvg(mf.value).then(r => { window.__r = r; }, e => { window.__r = {err: String(e)}; }); null")
    check("SVG が作れる", wait("window.__r !== null", 60), True)
    r = js("window.__r"); sv = r.get("svg", "")
    check("SVG は、式がパス（ベクター）で、画像や文字の参照に頼らない", [sv.startswith("<?xml"), "<path" in sv, "foreignObject" not in sv, "<image" not in sv, "href=\"http" not in sv, "currentColor" not in sv], [True, True, True, True, True, True])
    check("SVG に大きさ（width・height・viewBox）がある", [r.get("w", 0) > 20, r.get("h", 0) > 10, "viewBox" in sv], [True, True, True])
    def pw(scale, clear_):
        js("window.__p = null; makePng(mf.value, %s, %s).then(r => { window.__p = r; }, e => { window.__p = 'ERR ' + e; }); null" % (scale, 'true' if clear_ else 'false'))
        wait("window.__p !== null", 60)
        import base64, struct
        raw = base64.b64decode(js("window.__p"))
        return raw[:8] == b"\x89PNG\r\n\x1a\n", struct.unpack(">II", raw[16:24]), raw[25], raw[26 + 0 + 0] if False else None
    ok1, (w1, h1), depth, _ = pw(1, False)
    ok2, (w2, h2), _, _ = pw(2, False)
    check("PNG が作れる", [ok1, ok2], [True, True])
    check("倍率を上げると、PNG が大きくなる（2 倍）", [abs(w2 - 2 * w1) <= 1, abs(h2 - 2 * h1) <= 1], [True, True])
    js("window.__px = null; (async () => { const b = await makePng(mf.value, 1, false), t = await makePng(mf.value, 1, true); const f = async s => { const i = new Image(); await new Promise(o => { i.onload = o; i.src = 'data:image/png;base64,' + s; }); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; const g = c.getContext('2d'); g.drawImage(i, 0, 0); return Array.from(g.getImageData(0, 0, 1, 1).data); }; window.__px = [await f(b), await f(t)]; })(); null")
    wait("window.__px !== null", 30)
    check("PNG の背景は、既定が白、「透明に」で透明", js("window.__px"), [[255, 255, 255, 255], [0, 0, 0, 0]])
    cat('基本'); clear(); item('分数'); js("document.getElementById('btnSaveSvg').click(); null"); settle()
    check("空欄が残っていると、SVG の保存も止める", '空欄' in js("document.getElementById('status').textContent"), True)
    clear(); js("mf.value = '\\\\frac{'; null"); settle()
    js("window.__r = null; makeSvg('\\\\frac{').then(r => { window.__r = 'OK'; }, e => { window.__r = 'ERR'; }); null"); wait("window.__r !== null", 30)
    check("書き方の誤りは、SVG にせず断る", js("window.__r"), 'ERR')
    # 部品・公式が、MathJax でも描ける（書き出しで失敗しない）
    js("window.__bad = null; (async () => { const bad = []; for (const it of ITEMS.concat(FORMULAS)) { try { await makeSvg(it.tex.split('□').join('x')); } catch (e) { bad.push(it.name + ': ' + (e.message || e)); } } window.__bad = bad; })(); null")
    check("部品・公式のすべてが、SVG にできる", [wait("window.__bad !== null", 120), js("window.__bad")], [True, []])
    # マウスで、位置の指定と範囲の選択
    clear(); js("mf.value = 'x+y+z+w'; mf.focus(); null"); settle(); time.sleep(.3)
    pts = js("(() => { const root = mf.shadowRoot, r = root.querySelector('.ML__latex').getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top + r.height / 2), Math.round(r.width)]; })()")
    def ptr(t_, x, y, buttons=1, shift='false'):
        js("mf.dispatchEvent(new PointerEvent('%s', {bubbles: true, cancelable: true, composed: true, clientX: %d, clientY: %d, button: 0, buttons: %d, shiftKey: %s, pointerId: 77, isPrimary: true, pointerType: 'mouse'})); null" % (t_, x, y, buttons, shift))
    L, Y, Wd = pts
    ptr('pointerdown', L + int(Wd * 0.45), Y); ptr('pointerup', L + int(Wd * 0.45), Y, 0); time.sleep(.2)
    p1 = js("mf.position")
    check("クリックで、カーソルが式の途中へ移る（末尾でも先頭でもない）", 0 < p1 < 7, True)
    ptr('pointerdown', L + int(Wd * 0.2), Y); ptr('pointermove', L + int(Wd * 0.7), Y); ptr('pointerup', L + int(Wd * 0.7), Y, 0); time.sleep(.2)
    rng = js("mf.selection.ranges[0]")
    check("ドラッグで、範囲を選べる", rng[1] > rng[0], True)
    ptr('pointerdown', L + int(Wd * 0.95), Y, 1, 'true'); ptr('pointerup', L + int(Wd * 0.95), Y, 0, 'true'); time.sleep(.2)
    rng2 = js("mf.selection.ranges[0]")
    check("Shift+クリックで、範囲を広げられる", [rng2[0] == rng[0] or rng2[0] == rng[1], rng2[1] > rng[1]], [True, True])
    # 分数の、短い分母の右の余白をクリックしても、分子へ飛ばない
    clear(); js("mf.value = '\\\\frac{abcdefgh}{2a}'; mf.focus(); null"); settle(); time.sleep(.4)
    gl = js("(() => { const g = Array.from(mf.shadowRoot.querySelectorAll('.ML__latex span')).filter(e => e.children.length === 0 && e.textContent === 'a'); const r = g[0].getBoundingClientRect(); return [Math.round(r.left), Math.round(r.top), Math.round(r.right), Math.round(r.bottom)]; })()")
    gy = (gl[1] + gl[3]) // 2
    ptr('pointerdown', gl[2] - 2, gy); ptr('pointerup', gl[2] - 2, gy, 0); time.sleep(.2)
    direct = js("mf.position")
    ptr('pointerdown', gl[2] + 25, gy); ptr('pointerup', gl[2] + 25, gy, 0); time.sleep(.2)
    blank = js("mf.position")
    check("分母の右の余白をクリックすると、分母の末尾へ移る（分子へ飛ばない）", [blank == direct, blank > 8], [True, True])
    ptr('pointerdown', gl[0] - 24, gy); ptr('pointerup', gl[0] - 24, gy, 0); time.sleep(.2)
    lp = js("mf.position")
    check("分母の左の余白をクリックしても、分子へ飛ばない（分母の先頭へ）", [8 < lp, lp < direct], [True, True])
    # Esc で、式が TeX コードに変わらない
    clear(); js("mf.value = 'x^2+1'; mf.focus(); mf.position = 2; null"); settle(); time.sleep(.3)
    prevented = js("(() => { const ta = mf.shadowRoot.querySelector('textarea'); const e = new KeyboardEvent('keydown', {key: 'Escape', code: 'Escape', bubbles: true, cancelable: true, composed: true}); (ta || mf).dispatchEvent(e); return e.defaultPrevented; })()"); time.sleep(.3)
    check("Esc を押しても、式は変わらない（TeX コード化しない）", [js("mf.value"), prevented], ['x^2+1', True])
    # コード欄の境界（ドラッグで高さを変える）
    check("コード欄の上の説明文は無く、境界線（ドラッグ用）がある", js("[!!document.getElementById('vsplit'), !document.getElementById('codehead')]"), [True, True])
    h0 = js("Math.round(document.getElementById('codeView').getBoundingClientRect().height)")
    js("(() => { const s = document.getElementById('vsplit'), r = s.getBoundingClientRect(); const ev = (t, y) => s.dispatchEvent(new PointerEvent(t, {bubbles: true, clientX: r.left + 20, clientY: y, pointerId: 1})); ev('pointerdown', r.top + 3); ev('pointermove', r.top - 60); ev('pointerup', r.top - 60); })(); null"); time.sleep(.6)
    h1 = js("Math.round(document.getElementById('codeView').getBoundingClientRect().height)")
    check("境界を上へドラッグすると、コード欄が高くなり、高さが保存される", [h1 > h0, api.get_prefs().get('codeH') == h1], [True, True])
    js("document.getElementById('vsplit').dispatchEvent(new MouseEvent('dblclick', {bubbles: true})); null"); time.sleep(.5)
    check("ダブルクリックで、元の高さへ戻る", js("Math.round(document.getElementById('codeView').getBoundingClientRect().height)"), 110)
    # ログ
    def text():
        p = api.log_info()["path"]
        return open(p, encoding="utf-8").read() if p and os.path.exists(p) else ""
    check("ログに、起動の経過が残る", "起動が完了しました" in text(), True)
    js("document.getElementById('btnAbout').click(); null"); time.sleep(.8)
    check("「情報」の窓に、ログの欄がある（オン）", js("[document.getElementById('aLog').checked, !!document.getElementById('aLogOpen')]"), [True, True])
    js("var c = document.getElementById('aLog'); c.checked = false; c.dispatchEvent(new Event('change')); null"); time.sleep(.6)
    n = len(text()); api.log("止めたあとの記録"); time.sleep(.3)
    check("オフにすると保存され、書かれなくなる", [api.get_prefs().get('log'), api.log_info()['on'], len(text()) == n], [False, False, True])
    js("var c = document.getElementById('aLog'); c.checked = true; c.dispatchEvent(new Event('change')); null"); time.sleep(.6)
    check("オンへ戻すと、また書かれる", ["ログを、オンにしました" in text(), api.log_info()['on']], [True, True])
    js("document.getElementById('dlgAbout').close(); setTimeout(() => { throw new Error('テスト用の例外'); }, 0); null"); time.sleep(.8)
    check("画面の例外が、ログに残る", "テスト用の例外" in text(), True)
    # --- 式の欄が壊れる不具合（サイトのサンプルを貼る→中身を消す→入力も「全部消す」も効かなくなり、保存されて起動し直しても直らなかった）
    clear()
    sample = "\\begin{center}中央揃え\\end{center}"
    js("(() => { const c = document.getElementById('codeView'); c.value = %s; c.dispatchEvent(new Event('input', { bubbles: true })); })()" % _json.dumps(sample)); settle()
    check("center を貼っても、根もとの center は外して入る", val(), "中央揃え")
    js("(() => { const c = document.getElementById('codeView'); c.value = '\\\\begin{center}\\\\end{center}'; c.dispatchEvent(new Event('input', { bubbles: true })); })()"); settle()
    check("空の環境（\\begin{center}\\end{center}）は、式として入れない", val(), "")
    item("分数")
    check("そのあとも、部品が入る（壊れた状態にならない）", "\\frac" in val(), True)
    clear()
    js("mf.value = '\\\\begin{center}\\\\end{center}'; null"); settle()                         # 壊れた式を、わざと流し込む（以前の版の再現）
    js("document.getElementById('btnClear').click(); null"); settle()
    check("壊れた欄でも、「全部消す」で、式もコード欄も空に戻る", [val(), js("document.getElementById('codeView').value")], ["", ""])
    item("分数")
    check("「全部消す」のあと、部品が入る", "\\frac" in val(), True)
    clear()
    api.set_prefs({'draft': '\\begin{center}\\end{center}'})                                        # 以前の版が保存した、壊れた式
    js("location.reload()") if False else None
    js("setMath(%s); onChange(); null" % _json.dumps('\\begin{center}\\end{center}')); settle()      # 起動時の復元と同じ関数
    check("壊れた式を復元しても、空で始まり、部品が入る", [val(), (item("分数"), "\\frac" in val())[1]], ["", True])
    clear()
    print('RESULT %d / %d' % (sum(results), len(results)), flush=True)
    w.destroy()


def drive_safe():
    try:
        drive()
    except BaseException:
        import traceback
        traceback.print_exc()
        print('RESULT 失敗（途中で例外）', flush=True)
        try:
            w.destroy()
        except Exception:
            pass


threading.Thread(target=drive_safe, daemon=True).start()
webview.start()
