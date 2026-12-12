# 第三者ライブラリのライセンス表示

Handy Math は、次のライブラリを、配布物（実行ファイル）に含めています。このアプリ自体のライセンスは、`LICENSE`（MIT）です。

| ライブラリ | 版 | ライセンス | 用途 |
| --- | --- | --- | --- |
| KaTeX（フォント KaTeX_* を含む） | 0.19.1 | MIT | 数式の組版（`vendor/katex/`） |
| MathLive | 0.111.4 | MIT | 式の編集（`vendor/mathlive.min.js`） |
| MathJax | 3.2.2 | Apache-2.0 | SVG・PNG の書き出し（`vendor/mathjax/tex-svg-full.js`） |
| Python | 3.10.6 | PSF License | 実行環境（実行ファイルに含む） |
| pywebview | 6.2.1 | BSD-3-Clause | ウィンドウと WebView2 の橋渡し |
| PyInstaller（実行ファイルを作る道具） | 6.22.3 | GPL-2.0-or-later ＋ ブートローダーの例外 | 実行ファイルの作成（生成物には、例外により、このアプリの MIT を適用できます） |

## MIT（KaTeX）

The MIT License (MIT)

Copyright (c) 2013-2020 Khan Academy and other contributors

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.

## MIT（MathLive）

Copyright (c) 2017 - present Arno Gourdol. All rights reserved.
 
Permission is hereby granted, free of charge, to any person obtaining a
copy of this software and associated documentation files (the "Software"), 
to deal in the Software without restriction, including without limitation 
the rights to use, copy, modify, merge, publish, distribute, sublicense, 
and/or sell copies of the Software, and to permit persons to whom the 
Software is furnished to do so, subject to the following conditions:
 
The above copyright notice and this permission notice shall be included in
all copies or substantial portions of the Software.
 
THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY, 
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER 
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING 
FROM, OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER 
DEALINGS IN THE SOFTWARE.

## Apache-2.0（MathJax）

MathJax の著作権表示とライセンス全文は、配布物の `vendor/mathjax/LICENSE.txt`（Apache License 2.0）にあります。
