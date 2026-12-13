import mathsyms as M


def test_名前で探せる():
    names = [x["name"] for x in M.search("ぶんすう")]
    assert names == ["分数"]
    assert any("平方根" in n for n in (x["name"] for x in M.search("ルート")))


def test_全角半角と大文字小文字を区別しない():
    assert M.search("ＳＩＮ") == M.search("sin") and M.search("sin")


def test_語はすべて含むものだけ():
    assert [x["name"] for x in M.search("ギリシャ アルファ")] == ["α（アルファ）"]
    assert M.search("存在しない語zzz") == []


def test_空の検索は全部返す():
    assert len(M.search("")) == len(M.items()) + len(M.formulas())


def test_ひな形の波括弧は釣り合う():
    for it in M.items():
        t = it["tex"]
        assert t.count("{") - t.count(r"\{") == t.count("}") - t.count(r"\}"), t


def test_分類は一覧に載っているものだけ():
    assert {it["cat"] for it in M.items()} <= set(M.CATEGORIES)
    assert set(M.CATEGORIES) == {it["cat"] for it in M.items()}


def test_名前は重複しない():
    ns = [it["name"] for it in M.items()]
    assert len(ns) == len(set(ns))


def test_公式は部品と別に持ち_空欄を含まない():
    fs = M.formulas()
    assert len(fs) >= 30
    assert {f["cat"] for f in fs} == set(M.FORMULA_CATEGORIES)
    assert not any(M.PH in f["tex"] for f in fs)
    assert not any(f["name"] in ("1 次式", "解の公式") for f in M.items())
    ns = [f["name"] for f in fs]
    assert len(ns) == len(set(ns))
    for f in fs:
        tx = f["tex"]
        assert tx.count("{") - tx.count(r"\{") == tx.count("}") - tx.count(r"\}"), tx


def test_公式も探せる():
    assert any("解の公式" in x["name"] for x in M.search("解の公式"))
    assert any("ベイズ" in x["name"] for x in M.search("ベイズ"))


def test_行列():
    s = M.build_matrix([["a", "b"], ["c", "d"]])
    assert s == "\\begin{pmatrix}\n  a & b \\\\\n  c & d\n\\end{pmatrix}"


def test_行列の空欄は目印にし_末尾の空行と空列は落とす():
    s = M.build_matrix([["1", ""], ["", "2"], ["", ""]])
    assert "□" in s and s.count("\\\\") == 1
    s2 = M.build_matrix([["1", "2", ""], ["3", "4", ""]])
    assert s2.count("&") == 2


def test_拡大係数行列は縦線を引く():
    s = M.build_matrix([["1", "2", "3"], ["4", "5", "6"]], "bmatrix", True)
    assert "{cc|c}" in s and "\\left[" in s and "\\right]" in s


def test_知らない行列の種類は断る():
    try:
        M.build_matrix([["a"]], "evil")
        assert False
    except ValueError:
        pass


def test_場合分け():
    s = M.build_cases([["x", "x \\ge 0"], ["-x", ""]])
    assert "x & x \\ge 0" in s and "-x & \\text{それ以外}" in s


def test_等号そろえと連立():
    assert "a &= b" in M.build_system([["a = b"], ["c = d"]])
    assert "x & = 1" in M.build_aligned([["x", "= 1"]])


def test_空の表は空():
    for k in ("matrix", "cases", "aligned", "system"):
        assert M.build_table(k, [["", ""]]) == ""


def test_markdown用():
    assert M.wrap_markdown("a\nb", "inline") == "$a b$"
    assert M.wrap_markdown("x", "block") == "$$\nx\n$$"
    assert M.wrap_markdown("x", "fence") == "```math\nx\n```"


def test_複数行の部品は式全体の環境か式の途中の環境():
    ms = [x for x in M.items() if x["cat"] == "複数行"]
    assert len(ms) == 12
    envs = {x["tex"].split("}")[0] for x in ms}
    assert "\\begin{align" in envs and "\\begin{aligned" in envs and "\\begin{cases" in envs
    for x in ms:
        assert M.PH in x["tex"] and x["tex"].count("\\begin") == x["tex"].count("\\end")


def test_TeXファイル_式だけのファイルは全体が1つ():
    r = M.extract_math("\\frac{a}{b} % メモ\n")
    assert [(p["kind"], p["tex"]) for p in r] == [("whole", "\\frac{a}{b}")]


def test_TeXファイル_囲みは外す():
    assert M.extract_math("$$\n\\sum x\n$$")[0]["tex"] == "\\sum x"
    assert M.extract_math("\\[ x^2 \\]")[0]["tex"] == "x^2"


def test_TeXファイル_文書は式を列挙し_コメントとエスケープを読み分ける():
    doc = "\\documentclass{x}\\begin{document}文 $a+b$ と\\[ x^2 \\] 100\\% 50円 % $c$\n\\begin{align}p&=q\\\\r&=s\\end{align}\\end{document}"
    r = M.extract_math(doc)
    assert [(p["kind"], p["tex"][:8]) for p in r] == [("inline", "a+b"), ("display", "x^2"), ("display", "\\begin{a")]


def test_TeXファイル_式の無い文書は空():
    assert M.extract_math("\\documentclass{x}\\begin{document}なし\\end{document}") == []


def test_TeXファイルを読む_文字コードはUTF8とCP932(tmp_path):
    import handy_math as H
    a = tmp_path / "a.tex"
    a.write_bytes("\\frac{あ}{2}".encode("utf-8-sig"))
    b = tmp_path / "b.tex"
    b.write_bytes("\\frac{あ}{2}".encode("cp932"))
    assert H.read_tex_file(str(a))["pieces"][0]["tex"] == "\\frac{あ}{2}"
    assert H.read_tex_file(str(b))["pieces"][0]["tex"] == "\\frac{あ}{2}"
    c = tmp_path / "c.tex"
    c.write_text("\\documentclass{x}\\begin{document}本文だけ\\end{document}", encoding="utf-8")
    assert "error" in H.read_tex_file(str(c))
