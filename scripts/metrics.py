"""メトリクス契約（AGENTS.md「メトリクス契約」が正）の唯一の置き場。

SVG 抽出（``extract_ai_glyphs``）と OTF 生成（``build_font``）が同じ値を使う。
``build_font`` は libcairo に依存しないので、cairosvg を import する ``extract_ai_glyphs``
からではなく本モジュールから読む。
"""
from __future__ import annotations

UPM = 1000
VIEWBOX = 512                     # 本家 extract_glyphs と同じ SVG キャンバス（px）
SCALE = VIEWBOX / UPM             # フォント座標(u) → SVG px
WIN_TOP, WIN_BOTTOM = 793, -198   # 本家 OS/2 win 帯（不変）。win 帯上端が SVG の y=0
TYPO_ASCENDER, TYPO_DESCENDER = 660, -400   # 本家 hhea / typo（不変）
CAP_HEIGHT = 661                  # 行上端が来るフォント座標（大文字上端）
X_HEIGHT = 462                    # 本家 OS/2 sxHeight
UNITS_PER_MM = CAP_HEIGHT / 10.0  # 欧文 .ai の大文字高 10mm = 661u
SIDE_BEARING = 30                 # CJK の左右の余白（u）。本家の大文字 H・M の余白に揃える
FULLWIDTH_SPACE_ADVANCE = 661     # U+3000 の送り幅（u）。原本の全角ピッチ 10mm


def cjk_advance(ink_width: float) -> int:
    """CJK グリフの送り幅（u）。インク幅の左右に ``SIDE_BEARING`` を足す。"""
    return round(ink_width) + 2 * SIDE_BEARING
