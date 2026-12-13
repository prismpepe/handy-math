# Handy Math

> **お知らせ（2026-12-14）**: v0.1.0 には、式によっては式の欄が壊れて、入力も「全部消す」もできなくなる致命的な不具合があったため、ダウンロードを取り下げました。**v0.2.0 以降をお使いください。** v0.1.0 を使っていた方は、[最新版](https://github.com/prismpepe/handy-math/releases/latest)へ更新をお願いします。式の欄が壊れたときは、アプリを閉じて、v0.2.0 を起動すれば直ります。

Windows 11 向けの、数式エディタです。**TeX を知らなくても**、日本語で部品を探して、表で打ち込んで、KaTeX の数式を作れます。

Python と pywebview で作り、数式の組版は [KaTeX](https://katex.org/)（Microsoft Edge の WebView2 の中で動きます）。

![Handy Math の画面（部品と、解の公式）](docs/images/HandyMath-main.png)

姉妹アプリ: [Handy Chart](https://github.com/prismpepe/handy-chart)（グラフ）・[Handy Diagram](https://github.com/prismpepe/handy-diagram)（図）。

## 主な機能

- **式は、見た目のまま直接直す**: 右の式をクリックして、そのまま編集します（TeX のコードは、書かなくても済みます）。`/` で分数、`^` で上付き、`_` で下付き、`sqrt` で平方根、`pi` で π。
- **日本語で探して入れる**: 「分数」「ルート」「総和」「積分」「アルファ」などで、部品を探せます。部品の絵（実際の見え方）を見て選べます。押すと、式のカーソルの位置へ入ります。式の一部を選んでから押すと、その部分が部品の中に入ります（例: `x+1` を選んで「平方根」）。分母など最後の □ に入れたいときは、Shift を押しながら押します。
- **公式・例は、別のメニュー**: 解の公式・微分の定義・ベイズの定理・オイラーの公式など、完成した式を 38 個。入れたあとで、自由に直せます。
- **表から作る**: 行列・拡大係数行列・連立方程式・場合分け・式の等号そろえは、表に書いて、式へ入れます。Excel の表も貼り付けられます。
- **空欄（□）の入れ忘れを防ぐ**: 空欄が残っていると警告を出し、コピーと保存を止めます。「次の空欄へ」（Tab キーでも）で移れます。
- **画像で保存**: SVG（式をパスにしたベクター。Word・PowerPoint・図形ソフトで使えます）と PNG（倍率 1〜4、背景を透明にもできる）。画面の表示とは別に MathJax で作るので、字形が少し違うことがあります。
- **出力**: Markdown 用（`$$ … $$`・`$…$`・` ```math `）のコピーと `.md` 保存、TeX コードのコピー。Handy Markdown Editor にそのまま貼れます。TeX ファイル（.tex）の読み込みもできます（文書の中の式は、一覧から選べます）。複数行の式（align・gather・cases など）は、分類「複数行」の部品で入れ、行を足すときは Ctrl+Enter を押します。
- **「★ よく使う」**: 部品・公式の右上の ☆ を押すと登録できます（30 個まで）。ドラッグで並べ替え。複数のウィンドウでも、互いの変更を消しません。
- **動作の記録（ログ）**: 起動・終了・エラーだけを `%APPDATA%\HandyMath\HandyMath.log` に残します（式の中身は書きません）。右上の「ⓘ」で、オン・オフと、ログの場所を開く操作ができます。
- 元に戻す（Ctrl+Z）が、部品を入れたあとでも効きます。入力中の式は、次に起動したときも残ります。

## ギャラリー

画像をクリックすると大きく見られます。

### 部品（11 グループ）

<table>
<tr>
<td align="center"><a href="docs/images/HandyMath-parts-basic.png"><img src="docs/images/HandyMath-parts-basic.png" width="230" alt="基本"></a><br>基本</td>
<td align="center"><a href="docs/images/HandyMath-parts-sum.png"><img src="docs/images/HandyMath-parts-sum.png" width="230" alt="総和・積分・極限"></a><br>総和・積分・極限</td>
<td align="center"><a href="docs/images/HandyMath-parts-bracket.png"><img src="docs/images/HandyMath-parts-bracket.png" width="230" alt="括弧"></a><br>括弧</td>
<td align="center"><a href="docs/images/HandyMath-parts-ops.png"><img src="docs/images/HandyMath-parts-ops.png" width="230" alt="演算・関係"></a><br>演算・関係</td>
</tr>
<tr>
<td align="center"><a href="docs/images/HandyMath-parts-func.png"><img src="docs/images/HandyMath-parts-func.png" width="230" alt="関数"></a><br>関数</td>
<td align="center"><a href="docs/images/HandyMath-parts-set.png"><img src="docs/images/HandyMath-parts-set.png" width="230" alt="集合・論理"></a><br>集合・論理</td>
<td align="center"><a href="docs/images/HandyMath-parts-arrow.png"><img src="docs/images/HandyMath-parts-arrow.png" width="230" alt="矢印"></a><br>矢印</td>
<td align="center"><a href="docs/images/HandyMath-parts-deco.png"><img src="docs/images/HandyMath-parts-deco.png" width="230" alt="装飾"></a><br>装飾</td>
</tr>
<tr>
<td align="center"><a href="docs/images/HandyMath-parts-unit.png"><img src="docs/images/HandyMath-parts-unit.png" width="230" alt="物理・単位"></a><br>物理・単位</td>
<td align="center"><a href="docs/images/HandyMath-parts-greek.png"><img src="docs/images/HandyMath-parts-greek.png" width="230" alt="ギリシャ文字"></a><br>ギリシャ文字</td>
<td align="center"><a href="docs/images/HandyMath-multiline.png"><img src="docs/images/HandyMath-multiline.png" width="230" alt="複数行"></a><br>複数行</td>
<td></td>
</tr>
</table>

### 公式・例（7 グループ）

<table>
<tr>
<td align="center"><a href="docs/images/HandyMath-formulas-algebra.png"><img src="docs/images/HandyMath-formulas-algebra.png" width="230" alt="代数・方程式"></a><br>代数・方程式</td>
<td align="center"><a href="docs/images/HandyMath-formulas-calculus.png"><img src="docs/images/HandyMath-formulas-calculus.png" width="230" alt="微分・積分"></a><br>微分・積分</td>
<td align="center"><a href="docs/images/HandyMath-formulas-trig.png"><img src="docs/images/HandyMath-formulas-trig.png" width="230" alt="三角関数"></a><br>三角関数</td>
<td align="center"><a href="docs/images/HandyMath-formulas-series.png"><img src="docs/images/HandyMath-formulas-series.png" width="230" alt="数列・級数"></a><br>数列・級数</td>
</tr>
<tr>
<td align="center"><a href="docs/images/HandyMath-formulas-stats.png"><img src="docs/images/HandyMath-formulas-stats.png" width="230" alt="確率・統計"></a><br>確率・統計</td>
<td align="center"><a href="docs/images/HandyMath-formulas-linalg.png"><img src="docs/images/HandyMath-formulas-linalg.png" width="230" alt="線形代数"></a><br>線形代数</td>
<td align="center"><a href="docs/images/HandyMath-formulas-physics.png"><img src="docs/images/HandyMath-formulas-physics.png" width="230" alt="物理"></a><br>物理</td>
<td></td>
</tr>
</table>

### 表から作る（5 種類）

<table>
<tr>
<td align="center"><a href="docs/images/HandyMath-table-matrix.png"><img src="docs/images/HandyMath-table-matrix.png" width="230" alt="行列"></a><br>行列</td>
<td align="center"><a href="docs/images/HandyMath-table-augmented.png"><img src="docs/images/HandyMath-table-augmented.png" width="230" alt="拡大係数行列"></a><br>拡大係数行列</td>
<td align="center"><a href="docs/images/HandyMath-table-system.png"><img src="docs/images/HandyMath-table-system.png" width="230" alt="連立方程式"></a><br>連立方程式</td>
<td align="center"><a href="docs/images/HandyMath-table-cases.png"><img src="docs/images/HandyMath-table-cases.png" width="230" alt="場合分け"></a><br>場合分け</td>
</tr>
<tr>
<td align="center"><a href="docs/images/HandyMath-table-aligned.png"><img src="docs/images/HandyMath-table-aligned.png" width="230" alt="式の等号そろえ"></a><br>式の等号そろえ</td>
<td></td>
<td></td>
<td></td>
</tr>
</table>

### そのほか

<table>
<tr>
<td align="center"><a href="docs/images/HandyMath-search.png"><img src="docs/images/HandyMath-search.png" width="230" alt="部品を探す"></a><br>部品を探す</td>
<td align="center"><a href="docs/images/HandyMath-placeholder.png"><img src="docs/images/HandyMath-placeholder.png" width="230" alt="空欄の警告"></a><br>空欄の警告</td>
<td align="center"><a href="docs/images/HandyMath-fav.png"><img src="docs/images/HandyMath-fav.png" width="230" alt="★ よく使う"></a><br>★ よく使う</td>
<td></td>
</tr>
</table>

## 使う

実行ファイル（`HandyMath.exe`）を起動します。インストールは不要です。動作環境は、Windows 11 と Microsoft Edge WebView2 ランタイム（Windows 11 には標準で入っています）です。使い方は、[取扱説明書](docs/取扱説明書.md)を見てください。仕様は、[簡易仕様書](docs/簡易仕様書.md)に、変更点は、[更新履歴](docs/更新履歴.md)にあります。

## 作る（開発者向け）

```powershell
.\build.cmd                                              # dist\HandyMath.exe
.\.venv\Scripts\python -m pytest                         # 部品・表の処理のテスト
.\.venv\Scripts\python tests\gui_check.py                # 実際の画面での確認
```

- `vendor/`: KaTeX（部品の絵）・MathLive（式の編集）・MathJax（SVG・PNG の書き出し）。
- `mathsyms.py`: 部品・公式の一覧（日本語の名前 → TeX のひな形）と、表から式を作る処理。画面に依存しません。
- `handy_math.py`: アプリ本体（ウィンドウ・設定・保存）。`ui.html`: 画面。共通部品は `..\HandyCore`。

## これから

- 手書き・画像からの式の認識

## ライセンス

MIT。同梱するライブラリは `THIRD_PARTY_NOTICES.md` を見てください。
