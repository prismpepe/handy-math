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
    clear(); js("mf.value = 'x+1'; mf.executeCommand('selectAll'); null"); settle(); time.sleep(.4)
    check("式の一部を選ぶと、「選んだ部分を入れる場所」の案内が出る", js("[!document.getElementById('selInfo').hidden, document.getElementById('selTo').value]"), [True, "1"])
    js("var s = document.getElementById('selTo'); s.value = '2'; null"); item('分数')
    check("入れる場所を「2 番目」にすると、分母に入る", val(), r"\frac{\placeholder{}}{x+1}")
    clear(); js("mf.value = 'x+1'; mf.executeCommand('selectAll'); document.getElementById('selTo').value = '4'; null"); settle(); item('分数')
    check("「4 番目」でも、分数（□ は 2 つ）の最後の □（分母）に入り、知らせが出る", [val(), '2 つ' in js("document.getElementById('status').textContent")], [r"\frac{\placeholder{}}{x+1}", True])
    clear(); js("mf.value = 'x+1'; mf.executeCommand('selectAll'); document.getElementById('selTo').value = 'last'; null"); settle(); item('分数')
    check("入れる場所を「最後」にしても、分母に入る", val(), r"\frac{\placeholder{}}{x+1}")
    js("document.getElementById('selTo').value = '1'; null")
    clear(); settle(); time.sleep(.4)
    check("何も選んでいなければ、案内は出ない", js("document.getElementById('selInfo').hidden"), True)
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
    check("「TeX 読み込み」と「全部消す」は、式の欄の右上にある", js("Array.from(document.querySelectorAll('#rhead button')).map(e => e.id)"), ['btnLoad', 'btnClear'])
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
    # TeX から読み込む
    clear()
    js("document.getElementById('btnLoad').click(); document.getElementById('loadText').value = '$$ x^2 + 1 $$'; document.getElementById('dlgLoad').close('ok'); null"); settle()
    check("TeX（$$ … $$）から読み込める", val(), "x^2 + 1")
    # 下書き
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
    # 選んだ部分を入れる場所: □ が 2 つ以上のすべての部品で、どの番号を選んでも、その番号の □ に入る
    js("window.__sel = null; (async () => { const bad = []; for (const it of ITEMS) { const total = (it.tex.match(/□/g) || []).length; if (total < 2) continue; for (const w of ['1', '2', '3', '4', 'last']) { mf.value = 'x+1'; mf.executeCommand('selectAll'); $('selTo').value = w; insertTex(it.tex); const n = w === 'last' ? total : Math.min(+w, total); let i = 0; const want = it.tex.replace(/□/g, () => { i++; return i === n ? 'X' : '\\\\placeholder{}'; }); const got = mf.value.replace('x+1', 'X'); if (got.replace(/\\s/g, '') !== want.replace(/\\s/g, '')) bad.push(it.name + ' ' + w + ': ' + got + ' / ' + want); } } $('selTo').value = '1'; window.__sel = bad; })(); null")
    wait("window.__sel !== null", 60)
    check("□ が 2 つ以上の全部品で、選んだ部分が、指定した番号の □ に入る", js("window.__sel"), [])
    # 部品を入れた直後（空の □ が選ばれている状態）は、「選んだ部分」に数えない
    clear(); item('n 乗根'); settle(); time.sleep(.4)
    check("部品を入れた直後（空の □ が選ばれている）は、「選んだ部分を入れる場所」の案内を出さない", js("[document.getElementById('selInfo').hidden, hasSelection()]"), [True, False])
    js("document.getElementById('selTo').value = '2'; null"); item('分数'); settle()
    check("空の □ が選ばれているときは、番号に関係なく、□ をそのまま部品に置き換える（選んだ部分は無い）", js("mf.value.replace(/\\s/g, '')").count('placeholder') >= 3, True)
    js("document.getElementById('selTo').value = '1'; null")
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
    print('RESULT %d / %d' % (sum(results), len(results)), flush=True)
    w.destroy()


threading.Thread(target=drive, daemon=True).start()
webview.start()
