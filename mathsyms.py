"""数式の部品（日本語の名前 → TeX のひな形）と、表から式を作る処理。画面に依存しない。

ひな形の「□」は、入力の目印。画面で Tab を押すと次の □ へ移り、そこへ打ち込める。
TeX を知らなくても、日本語の名前（「分数」「ルート」「総和」…）で探して入れられるようにするのが目的。
"""

PH = "□"

# (分類, 名前, 探すときの別名, ひな形)
ITEMS = [
    # --- 基本 ---
    ("基本", "分数", "ぶんすう 割り算 わり算 フラクション", r"\frac{□}{□}"),
    ("基本", "べき乗（上付き）", "二乗 三乗 乗 累乗 指数 上付き", r"□^{□}"),
    ("基本", "添字（下付き）", "下付き 添え字 インデックス", r"□_{□}"),
    ("基本", "上下の添字", "上付き 下付き 両方", r"□_{□}^{□}"),
    ("基本", "平方根（ルート）", "ルート 根号 √ へいほうこん", r"\sqrt{□}"),
    ("基本", "n 乗根", "立方根 ルート 根号", r"\sqrt[□]{□}"),
    ("基本", "絶対値", "ぜったいち", r"\left| □ \right|"),
    ("基本", "ノルム", "大きさ 長さ", r"\left\| □ \right\|"),
    ("基本", "階乗", "かいじょう !", r"□!"),
    ("基本", "二項係数（組合せ）", "コンビネーション 組み合わせ 選ぶ", r"\binom{□}{□}"),
    ("基本", "日本語の文字", "テキスト 文字 説明 注釈", r"\text{□}"),
    # --- 総和・積分・極限 ---
    ("総和・積分・極限", "総和（シグマ）", "シグマ 和 合計 Σ", r"\sum_{□=□}^{□} □"),
    ("総和・積分・極限", "総積（パイ）", "パイ 積 Π", r"\prod_{□=□}^{□} □"),
    ("総和・積分・極限", "定積分", "積分 インテグラル ∫", r"\int_{□}^{□} □ \, d□"),
    ("総和・積分・極限", "不定積分", "積分 インテグラル ∫", r"\int □ \, d□"),
    ("総和・積分・極限", "二重積分", "重積分 インテグラル", r"\iint_{□} □ \, d□ \, d□"),
    ("総和・積分・極限", "周回積分", "線積分 インテグラル", r"\oint_{□} □ \, d□"),
    ("総和・積分・極限", "極限（リミット）", "リミット lim", r"\lim_{□ \to □} □"),
    ("総和・積分・極限", "微分（d/dx）", "ディー びぶん 導関数", r"\frac{d□}{d□}"),
    ("総和・積分・極限", "偏微分", "へんびぶん パーシャル ∂", r"\frac{\partial □}{\partial □}"),
    ("総和・積分・極限", "ラプラシアン", "ナブラ ∇", r"\nabla^2 □"),
    ("総和・積分・極限", "最大・最小（max・min）", "最大 最小 マックス ミニマム", r"\max_{□} □"),
    ("総和・積分・極限", "上限（sup）", "スープレマム 上限 下限 inf", r"\sup_{□} □"),
    # --- 括弧 ---
    ("括弧", "丸括弧（大）", "かっこ 括弧 ( )", r"\left( □ \right)"),
    ("括弧", "角括弧（大）", "かっこ 括弧 [ ]", r"\left[ □ \right]"),
    ("括弧", "波括弧（大）", "かっこ 括弧 { }", r"\left\{ □ \right\}"),
    ("括弧", "山括弧（内積）", "かっこ 括弧 ⟨ ⟩ 内積", r"\left\langle □ , □ \right\rangle"),
    ("括弧", "床関数", "ゆか ガウス記号 切り捨て", r"\lfloor □ \rfloor"),
    ("括弧", "天井関数", "てんじょう 切り上げ", r"\lceil □ \rceil"),
    ("括弧", "上に波括弧", "上かっこ ブレース", r"\overbrace{□}^{□}"),
    ("括弧", "下に波括弧", "下かっこ ブレース", r"\underbrace{□}_{□}"),
    # --- 演算・関係 ---
    ("演算・関係", "かける（×）", "掛ける 乗算 かけ算", r"\times"),
    ("演算・関係", "かける（・）", "ドット 中点", r"\cdot"),
    ("演算・関係", "割る（÷）", "除算 わり算", r"\div"),
    ("演算・関係", "プラスマイナス", "± 正負", r"\pm"),
    ("演算・関係", "マイナスプラス", "∓", r"\mp"),
    ("演算・関係", "等しくない", "≠ ノットイコール", r"\neq"),
    ("演算・関係", "ほぼ等しい", "≈ 近似", r"\approx"),
    ("演算・関係", "合同・恒等", "≡ 同値", r"\equiv"),
    ("演算・関係", "比例する", "∝", r"\propto"),
    ("演算・関係", "以下（≦）", "≤ 小なりイコール 以下", r"\leq"),
    ("演算・関係", "以上（≧）", "≥ 大なりイコール 以上", r"\geq"),
    ("演算・関係", "よりずっと小さい", "≪", r"\ll"),
    ("演算・関係", "よりずっと大きい", "≫", r"\gg"),
    ("演算・関係", "無限大", "∞ むげんだい", r"\infty"),
    ("演算・関係", "三点リーダー（横）", "… 省略 ドット", r"\cdots"),
    ("演算・関係", "三点リーダー（縦）", "⋮ 省略 ドット", r"\vdots"),
    ("演算・関係", "三点リーダー（斜め）", "⋱ 省略 ドット", r"\ddots"),
    ("演算・関係", "度", "° 角度", r"^{\circ}"),
    ("演算・関係", "割る（余り）", "mod 剰余 あまり", r"\bmod"),
    # --- 関数 ---
    ("関数", "sin（正弦）", "サイン 三角関数 正弦", r"\sin □"),
    ("関数", "cos（余弦）", "コサイン 三角関数 余弦", r"\cos □"),
    ("関数", "tan（正接）", "タンジェント 三角関数 正接", r"\tan □"),
    ("関数", "log（対数）", "ログ 対数", r"\log_{□} □"),
    ("関数", "ln（自然対数）", "ログ 対数 エルエヌ", r"\ln □"),
    ("関数", "exp（指数関数）", "イー エクスポネンシャル 指数", r"\exp(□)"),
    ("関数", "e の x 乗", "ネイピア数 自然対数の底", r"e^{□}"),
    ("関数", "行列式（det）", "デット 行列", r"\det □"),
    ("関数", "最大公約数（gcd）", "ジーシーディー 公約数", r"\gcd(□, □)"),
    ("関数", "関数の対応", "写像 f: A → B", r"f \colon □ \to □"),
    # --- 集合・論理 ---
    ("集合・論理", "属する（∈）", "要素 含まれる", r"\in"),
    ("集合・論理", "属さない（∉）", "要素 含まれない", r"\notin"),
    ("集合・論理", "部分集合（⊂）", "含む 集合", r"\subset"),
    ("集合・論理", "部分集合（⊆）", "含む 集合 イコール", r"\subseteq"),
    ("集合・論理", "和集合（∪）", "ユニオン 合併", r"\cup"),
    ("集合・論理", "共通部分（∩）", "インターセクション 交わり", r"\cap"),
    ("集合・論理", "空集合", "∅ くうしゅうごう", r"\emptyset"),
    ("集合・論理", "集合の内包表記", "条件 集合 { | }", r"\left\{ □ \mid □ \right\}"),
    ("集合・論理", "任意の（∀）", "すべての 全称 フォーオール", r"\forall"),
    ("集合・論理", "存在する（∃）", "ある 存在 イグジスト", r"\exists"),
    ("集合・論理", "ならば（⇒）", "含意 ならば", r"\Rightarrow"),
    ("集合・論理", "同値（⇔）", "必要十分 ならば かつ", r"\Leftrightarrow"),
    ("集合・論理", "かつ（∧）", "アンド 論理積", r"\land"),
    ("集合・論理", "または（∨）", "オア 論理和", r"\lor"),
    ("集合・論理", "否定（¬）", "ノット", r"\lnot"),
    ("集合・論理", "実数・整数などの記号", "実数 整数 自然数 有理数 複素数 R Z N Q C", r"\mathbb{R}"),
    # --- 複数行（式を何行にも並べる） ---
    # 「式全体」を置き換える環境（align・gather・multline）と、式の途中へ入れられる環境（aligned・gathered・split・cases・array）がある。
    # 前者は、いま書いている式があれば最初のセルへ取り込む（画面側の処理）。MathLive が読めない equation・alignat・flalign は、読み込み時に align へ置き換える。
    ("複数行", "等号をそろえて並べる（align・番号つき）", "align アライン 複数行 数式番号 連立 変形 式変形 等号そろえ", r"\begin{align}□ &= □ \\ □ &= □\end{align}"),
    ("複数行", "等号をそろえて並べる（align*・番号なし）", "align アライン 複数行 数式番号なし 式変形 等号そろえ", r"\begin{align*}□ &= □ \\ □ &= □\end{align*}"),
    ("複数行", "番号つきの 1 行の式（equation）", "equation イコール 数式番号 式番号 番号つき 1行", r"\begin{align}□\end{align}"),
    ("複数行", "中央にそろえて並べる（gather・番号つき）", "gather ギャザー 複数行 中央 中央揃え 並べる", r"\begin{gather}□ \\ □\end{gather}"),
    ("複数行", "中央にそろえて並べる（gather*・番号なし）", "gather ギャザー 複数行 中央 中央揃え 並べる", r"\begin{gather*}□ \\ □\end{gather*}"),
    ("複数行", "長い式を折り返す（multline・番号つき）", "multline マルチライン 長い式 折り返し 改行", r"\begin{multline}□ \\ □\end{multline}"),
    ("複数行", "長い式を折り返す（multline*・番号なし）", "multline マルチライン 長い式 折り返し 改行", r"\begin{multline*}□ \\ □\end{multline*}"),
    ("複数行", "式の中の等号そろえ（aligned）", "aligned 式の途中 等号 そろえ 複数行 括弧の中", r"\begin{aligned}□ &= □ \\ □ &= □\end{aligned}"),
    ("複数行", "式の中の中央そろえ（gathered）", "gathered 式の途中 中央 複数行", r"\begin{gathered}□ \\ □\end{gathered}"),
    ("複数行", "式の分割（split）", "split 分割 1つの式を複数行 数式番号", r"\begin{split}□ &= □ \\ &= □\end{split}"),
    ("複数行", "場合分け（cases）", "cases ケース 条件 分岐 場合わけ", r"\begin{cases}□ & □ \\ □ & □\end{cases}"),
    ("複数行", "配列（array）", "array 配列 表 縦線 罫線 複数行", r"\begin{array}{cc}□ & □ \\ □ & □\end{array}"),
    # --- 矢印 ---
    ("矢印", "右矢印", "→ 写像 向かう", r"\to"),
    ("矢印", "左矢印", "←", r"\leftarrow"),
    ("矢印", "左右矢印", "↔", r"\leftrightarrow"),
    ("矢印", "写像（↦）", "対応 マップ", r"\mapsto"),
    ("矢印", "上矢印", "↑", r"\uparrow"),
    ("矢印", "下矢印", "↓", r"\downarrow"),
    ("矢印", "文字つき右矢印", "上に文字 変換", r"\xrightarrow{□}"),
    # --- 装飾 ---
    ("装飾", "ベクトル（矢印）", "ベクトル 矢 → 上矢印", r"\vec{□}"),
    ("装飾", "ベクトル（太字）", "ベクトル 太字 ボールド", r"\boldsymbol{□}"),
    ("装飾", "平均（上線）", "バー 上線 平均", r"\overline{□}"),
    ("装飾", "ハット（推定値）", "ハット 山 推定", r"\hat{□}"),
    ("装飾", "チルダ", "~ ニョロ", r"\tilde{□}"),
    ("装飾", "ドット（時間微分）", "点 時間微分", r"\dot{□}"),
    ("装飾", "ツードット（2 階微分）", "点 2階 二階", r"\ddot{□}"),
    ("装飾", "下線", "アンダーライン", r"\underline{□}"),
    ("装飾", "筆記体", "カリグラフィー 花文字", r"\mathcal{□}"),
    ("装飾", "ドイツ文字", "フラクトゥール", r"\mathfrak{□}"),
    ("装飾", "立体（ローマン体）", "ローマン体 直立 単位", r"\mathrm{□}"),
    ("装飾", "色をつける", "カラー 赤 色", r"{\color{red} □}"),
    ("装飾", "枠で囲む", "ボックス 囲み 強調", r"\boxed{□}"),
    ("装飾", "打ち消し線", "キャンセル 約分 消す", r"\cancel{□}"),
    # --- 物理・単位 ---
    ("物理・単位", "単位つき数値", "単位 m kg 数値", r"□ \, \mathrm{□}"),
    ("物理・単位", "ベクトルの外積", "クロス 外積 ベクトル積", r"\vec{□} \times \vec{□}"),
    ("物理・単位", "ベクトルの内積", "ドット 内積 スカラー積", r"\vec{□} \cdot \vec{□}"),
    ("物理・単位", "オーム（Ω）", "抵抗 単位", r"\Omega"),
    ("物理・単位", "ヘルツ・毎秒", "周波数 単位", r"\mathrm{s^{-1}}"),
    ("物理・単位", "化学式（下付き）", "分子 H2O 化学", r"\mathrm{H_2O}"),
]

# 公式・例（部品ではなく、完成した式。入れたあとで、自由に直せる）。(分類, 名前, 別名, 式)
FORMULAS = [
    ("代数・方程式", "2 次方程式の解の公式", "解の公式 二次方程式 2次方程式", r"x = \frac{-b \pm \sqrt{b^2 - 4ac}}{2a}"),
    ("代数・方程式", "1 次関数", "直線 一次式 1次式", r"y = ax + b"),
    ("代数・方程式", "2 次関数（平方完成）", "放物線 頂点 二次関数", r"y = a(x - p)^2 + q"),
    ("代数・方程式", "展開の公式（和の 2 乗）", "乗法公式 因数分解", r"(a + b)^2 = a^2 + 2ab + b^2"),
    ("代数・方程式", "展開の公式（和と差の積）", "乗法公式 因数分解", r"(a + b)(a - b) = a^2 - b^2"),
    ("代数・方程式", "二項定理", "展開 パスカル", r"(a + b)^n = \sum_{k=0}^{n} \binom{n}{k} a^{n-k} b^k"),
    ("代数・方程式", "指数法則", "累乗 べき", r"a^m \cdot a^n = a^{m+n}, \quad (a^m)^n = a^{mn}"),
    ("代数・方程式", "対数の公式", "ログ 底の変換", r"\log_a b = \frac{\log_c b}{\log_c a}"),
    ("微分・積分", "微分の定義", "導関数 極限", r"f'(x) = \lim_{h \to 0} \frac{f(x+h) - f(x)}{h}"),
    ("微分・積分", "積の微分", "ライプニッツ 微分法則", r"(fg)' = f'g + fg'"),
    ("微分・積分", "合成関数の微分", "連鎖律 チェーンルール", r"\frac{dy}{dx} = \frac{dy}{du} \cdot \frac{du}{dx}"),
    ("微分・積分", "部分積分", "積分 法則", r"\int f(x) g'(x) \, dx = f(x) g(x) - \int f'(x) g(x) \, dx"),
    ("微分・積分", "微分積分学の基本定理", "積分 微分", r"\int_a^b f(x) \, dx = F(b) - F(a)"),
    ("微分・積分", "テイラー展開", "マクローリン 級数", r"f(x) = \sum_{n=0}^{\infty} \frac{f^{(n)}(a)}{n!} (x - a)^n"),
    ("微分・積分", "ガウス積分", "正規分布 積分", r"\int_{-\infty}^{\infty} e^{-x^2} \, dx = \sqrt{\pi}"),
    ("三角関数", "三平方の定理", "ピタゴラス 直角三角形", r"a^2 + b^2 = c^2"),
    ("三角関数", "sin² + cos² = 1", "三角関数の基本 相互関係", r"\sin^2 \theta + \cos^2 \theta = 1"),
    ("三角関数", "加法定理（sin）", "三角関数 和", r"\sin(\alpha \pm \beta) = \sin\alpha\cos\beta \pm \cos\alpha\sin\beta"),
    ("三角関数", "加法定理（cos）", "三角関数 和", r"\cos(\alpha \pm \beta) = \cos\alpha\cos\beta \mp \sin\alpha\sin\beta"),
    ("三角関数", "正弦定理", "三角形 外接円", r"\frac{a}{\sin A} = \frac{b}{\sin B} = \frac{c}{\sin C} = 2R"),
    ("三角関数", "余弦定理", "三角形", r"c^2 = a^2 + b^2 - 2ab\cos C"),
    ("三角関数", "オイラーの公式", "複素数 指数関数", r"e^{i\theta} = \cos\theta + i\sin\theta"),
    ("数列・級数", "等差数列の和", "数列 総和", r"S_n = \frac{n(a_1 + a_n)}{2}"),
    ("数列・級数", "等比数列の和", "数列 総和", r"S_n = \frac{a(1 - r^n)}{1 - r}"),
    ("数列・級数", "自然数の和", "総和 ガウス", r"\sum_{k=1}^{n} k = \frac{n(n+1)}{2}"),
    ("数列・級数", "自然数の 2 乗の和", "総和 平方", r"\sum_{k=1}^{n} k^2 = \frac{n(n+1)(2n+1)}{6}"),
    ("確率・統計", "条件付き確率", "確率", r"P(A \mid B) = \frac{P(A \cap B)}{P(B)}"),
    ("確率・統計", "ベイズの定理", "確率 事後確率", r"P(A \mid B) = \frac{P(B \mid A) P(A)}{P(B)}"),
    ("確率・統計", "平均と分散", "期待値 ばらつき", r"\bar{x} = \frac{1}{n} \sum_{i=1}^{n} x_i, \quad s^2 = \frac{1}{n} \sum_{i=1}^{n} (x_i - \bar{x})^2"),
    ("確率・統計", "正規分布の密度関数", "ガウス分布 確率密度", r"f(x) = \frac{1}{\sqrt{2\pi\sigma^2}} \exp\left( -\frac{(x - \mu)^2}{2\sigma^2} \right)"),
    ("確率・統計", "二項分布", "確率 組合せ", r"P(X = k) = \binom{n}{k} p^k (1-p)^{n-k}"),
    ("線形代数", "行列の積", "行列 掛け算", r"(AB)_{ij} = \sum_{k} a_{ik} b_{kj}"),
    ("線形代数", "固有値方程式", "固有ベクトル", r"A\mathbf{v} = \lambda \mathbf{v}"),
    ("線形代数", "2 × 2 の行列式", "行列式 デット", r"\begin{vmatrix} a & b \\ c & d \end{vmatrix} = ad - bc"),
    ("物理", "運動方程式", "ニュートン 力", r"\vec{F} = m\vec{a}"),
    ("物理", "質量とエネルギー", "アインシュタイン 相対性理論", r"E = mc^2"),
    ("物理", "オームの法則", "電圧 電流 抵抗", r"V = IR"),
    ("物理", "万有引力", "ニュートン 重力", r"F = G\frac{m_1 m_2}{r^2}"),
    ("物理", "シュレーディンガー方程式", "量子力学 波動関数", r"i\hbar \frac{\partial}{\partial t} \Psi = \hat{H} \Psi"),
    ("物理", "マクスウェル方程式（ガウスの法則）", "電磁気 発散", r"\nabla \cdot \vec{E} = \frac{\rho}{\varepsilon_0}"),
]
FORMULA_CATEGORIES = ["代数・方程式", "微分・積分", "三角関数", "数列・級数", "確率・統計", "線形代数", "物理"]

GREEK = [
    ("α", "alpha", "アルファ"), ("β", "beta", "ベータ"), ("γ", "gamma", "ガンマ"), ("δ", "delta", "デルタ"),
    ("ε", "epsilon", "イプシロン"), ("ζ", "zeta", "ゼータ"), ("η", "eta", "イータ"), ("θ", "theta", "シータ"),
    ("ι", "iota", "イオタ"), ("κ", "kappa", "カッパ"), ("λ", "lambda", "ラムダ"), ("μ", "mu", "ミュー"),
    ("ν", "nu", "ニュー"), ("ξ", "xi", "クサイ"), ("π", "pi", "パイ 円周率"), ("ρ", "rho", "ロー"),
    ("σ", "sigma", "シグマ"), ("τ", "tau", "タウ"), ("υ", "upsilon", "ウプシロン"), ("φ", "phi", "ファイ"),
    ("χ", "chi", "カイ"), ("ψ", "psi", "プサイ"), ("ω", "omega", "オメガ"),
    ("Γ", "Gamma", "ガンマ 大文字"), ("Δ", "Delta", "デルタ 大文字 差"), ("Θ", "Theta", "シータ 大文字"),
    ("Λ", "Lambda", "ラムダ 大文字"), ("Ξ", "Xi", "クサイ 大文字"), ("Π", "Pi", "パイ 大文字 総積"),
    ("Σ", "Sigma", "シグマ 大文字 総和"), ("Φ", "Phi", "ファイ 大文字"), ("Ψ", "Psi", "プサイ 大文字"),
    ("Ω", "Omega", "オメガ 大文字"),
]
for _ch, _name, _kana in GREEK:
    ITEMS.append(("ギリシャ文字", "%s（%s）" % (_ch, _kana.split()[0] + ("・大文字" if _name[0].isupper() else "")),
                  "ギリシャ " + _kana + " " + _name, "\\" + _name))

CATEGORIES = ["基本", "総和・積分・極限", "括弧", "複数行", "演算・関係", "関数", "集合・論理", "矢印", "装飾", "物理・単位", "ギリシャ文字"]


# 式の一部を選んでから部品を押したとき、選んだ部分が入る □ の番号（1 から数える）。書いていない部品は、1 番目。
# 「本体」にあたる所へ入れる（n 乗根ならルートの中、総和・積分なら、和や積分の対象）。
SELECTION_SLOT = {
    "n 乗根": 2,
    "総和（シグマ）": 4, "総積（パイ）": 4,
    "定積分": 3, "二重積分": 2, "周回積分": 2, "極限（リミット）": 3,
    "最大・最小（max・min）": 2, "上限（sup）": 2, "log（対数）": 2,
}


def items():
    """画面に渡す部品の一覧。{cat, name, kw, tex, into}。into は、選んだ部分が入る □ の番号。"""
    return [{"cat": c, "name": n, "kw": k, "tex": t, "into": SELECTION_SLOT.get(n, 1)} for c, n, k, t in ITEMS]


def formulas():
    """画面に渡す公式・例の一覧。完成した式なので、□ は含まない。"""
    return [{"cat": c, "name": n, "kw": k, "tex": t} for c, n, k, t in FORMULAS]


def search(query):
    """名前・別名・TeX に、空白で区切った語がすべて含まれる部品を返す（大文字小文字・全角半角の差は見ない）。"""
    import unicodedata
    def norm(s):
        return unicodedata.normalize("NFKC", s).lower()
    words = norm(query).split()
    out = []
    for it in items() + formulas():
        hay = norm(" ".join((it["name"], it["kw"], it["tex"], it["cat"])))
        if all(w in hay for w in words):
            out.append(it)
    return out


# ---------------------------------------------------------------- 表から式を作る

MATRIX_KINDS = {            # 名前 → 環境
    "丸括弧 ( )": "pmatrix", "角括弧 [ ]": "bmatrix", "波括弧 { }": "Bmatrix",
    "縦線（行列式）| |": "vmatrix", "二重縦線 ‖ ‖": "Vmatrix", "括弧なし": "matrix",
}


def _clean(rows):
    """空の末尾行・末尾列を落とす。列数は、最も長い行にそろえる。"""
    rows = [[str(c).strip() for c in r] for r in rows]
    while rows and not any(rows[-1]):
        rows.pop()
    if not rows:
        return []
    n = max(len(r) for r in rows)
    rows = [r + [""] * (n - len(r)) for r in rows]
    while n > 1 and not any(r[n - 1] for r in rows):
        n -= 1
        rows = [r[:n] for r in rows]
    return rows


def build_matrix(rows, kind="pmatrix", augmented=False):
    """行列。kind は環境名。augmented（拡大係数行列）なら、最後の列の前に縦線を引く。"""
    if kind not in MATRIX_KINDS.values():
        raise ValueError("知らない行列の種類です: %s" % kind)
    rows = _clean(rows)
    if not rows:
        return ""
    body = " \\\\\n".join("  " + " & ".join(c if c else PH for c in r) for r in rows)
    if augmented and len(rows[0]) >= 2:
        n = len(rows[0])
        left, right = {"pmatrix": ("(", ")"), "bmatrix": ("[", "]"), "Bmatrix": ("\\{", "\\}"),
                       "vmatrix": ("|", "|"), "Vmatrix": ("\\|", "\\|"), "matrix": (".", ".")}[kind]
        spec = "c" * (n - 1) + "|c"
        return "\\left%s \\begin{array}{%s}\n%s\n\\end{array} \\right%s" % (left, spec, body, right)
    return "\\begin{%s}\n%s\n\\end{%s}" % (kind, body, kind)


def build_cases(rows):
    """場合分け。各行は（式, 条件）。条件が空なら、「それ以外」とみなして otherwise にする。"""
    rows = _clean(rows)
    if not rows:
        return ""
    lines = []
    for r in rows:
        expr = r[0] or PH
        cond = r[1] if len(r) > 1 else ""
        lines.append("  %s & %s" % (expr, (cond if cond else "\\text{それ以外}") if any(r) else PH))
    return "\\begin{cases}\n" + " \\\\\n".join(lines) + "\n\\end{cases}"


def build_aligned(rows):
    """式の等号そろえ。各行は（左辺, 関係と右辺）。2 列目の頭に = などを書く。"""
    rows = _clean(rows)
    if not rows:
        return ""
    lines = []
    for r in rows:
        left = r[0]
        right = r[1] if len(r) > 1 else ""
        lines.append("  %s & %s" % (left, right))
    return "\\begin{aligned}\n" + " \\\\\n".join(lines) + "\n\\end{aligned}"


def build_system(rows):
    """連立方程式。1 行に 1 つの式。等号の位置をそろえる。"""
    rows = _clean([[r[0]] if r else [""] for r in rows])
    if not rows:
        return ""
    lines = []
    for r in rows:
        t = r[0]
        if "=" in t:
            a, b = t.split("=", 1)
            lines.append("  %s &= %s" % (a.strip(), b.strip()))
        else:
            lines.append("  %s" % t)
    return "\\left\\{\n\\begin{aligned}\n" + " \\\\\n".join(lines) + "\n\\end{aligned}\n\\right."


def build_table(kind, rows, option=""):
    """画面から呼ぶ入口。"""
    if kind == "matrix":
        return build_matrix(rows, option or "pmatrix", False)
    if kind == "augmented":
        return build_matrix(rows, option or "pmatrix", True)
    if kind == "cases":
        return build_cases(rows)
    if kind == "aligned":
        return build_aligned(rows)
    if kind == "system":
        return build_system(rows)
    raise ValueError("知らない表の種類です: %s" % kind)


def wrap_markdown(tex, mode="block"):
    """Markdown 用。block は $$ … $$、inline は $…$（1 行にする）、fence は ```math。"""
    tex = tex.strip()
    if mode == "inline":
        return "$" + " ".join(tex.split()) + "$"
    if mode == "fence":
        return "```math\n" + tex + "\n```"
    return "$$\n" + tex + "\n$$"


def remaining_placeholders(tex):
    return tex.count(PH)


# ---------------------------------------------------------------- TeX ファイルから式を取り出す

import re

_ENV_NAMES = r"equation\*?|align\*?|alignat\*?|flalign\*?|gather\*?|multline\*?|eqnarray\*?|displaymath"
_PIECE = re.compile(
    r"(?P<dd>\$\$(?P<dd_b>.+?)\$\$)"
    r"|(?P<br>\\\[(?P<br_b>.+?)\\\])"
    r"|(?P<env>\\begin\{(?P<name>" + _ENV_NAMES + r")\}.*?\\end\{(?P=name)\})"
    r"|(?P<inl>(?<![\\$])\$(?P<inl_b>[^$\n]+?)\$(?!\$))",
    re.S)
MAX_PIECES = 300


def _strip_comments(text):
    """TeX のコメント（% から行末まで。\\% は除く）を落とす。"""
    return re.sub(r"(?<!\\)%[^\n]*", "", text)


def extract_math(text):
    """TeX のファイルの中身から、式を取り出す。[{tex, kind, preview}]。kind は display（独立した式）・inline（文中）・whole（全体が 1 つの式）。

    ・\\documentclass や \\begin{document} のある「文書」なら、本文の中の式をすべて列挙する（選んでもらう）。
    ・式だけを書いたファイル（このアプリの「TeX 保存」が書くもの）は、全体を 1 つの式として返す。
      ただし、独立した式が 2 つ以上並んでいるファイルは、1 つずつ選べるよう列挙する。
    ・式が 1 つも見つからない文書は、空の一覧を返す（黙って全文を式にしない）。
    """
    text = _strip_comments(str(text).replace("\r\n", "\n").replace("\r", "\n")).strip()
    is_doc = bool(re.search(r"\\documentclass|\\begin\{document\}", text))
    scope = text
    m = re.search(r"\\begin\{document\}(.*)\\end\{document\}", text, re.S)
    if m:
        scope = m.group(1)
    pieces = []
    for mm in _PIECE.finditer(scope):
        if mm.group("dd") is not None:
            kind, tex = "display", mm.group("dd_b")
        elif mm.group("br") is not None:
            kind, tex = "display", mm.group("br_b")
        elif mm.group("env") is not None:
            kind, tex = "display", mm.group("env")
            if mm.group("name") == "displaymath":
                tex = re.sub(r"^\\begin\{displaymath\}|\\end\{displaymath\}$", "", tex)
        else:
            kind, tex = "inline", mm.group("inl_b")
        tex = tex.strip()
        if tex:
            pieces.append({"tex": tex, "kind": kind, "span": mm.span()})
    if not is_doc:
        display = [p for p in pieces if p["kind"] == "display"]
        if len(display) >= 2:
            pieces = display
        elif len(pieces) == 1 and pieces[0]["span"] == (0, len(scope)):
            pass                                                   # 全体が 1 つの式の囲み（$$ … $$ など）
        elif scope:
            pieces = [{"tex": scope, "kind": "whole", "span": (0, len(scope))}]
        else:
            pieces = []
    out = []
    for p in pieces[:MAX_PIECES]:
        one = " ".join(p["tex"].split())
        out.append({"tex": p["tex"], "kind": p["kind"], "preview": one if len(one) <= 70 else one[:70] + "…"})
    return out
