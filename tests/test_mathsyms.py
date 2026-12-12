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
    assert len(M.search("")) == len(M.items())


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
