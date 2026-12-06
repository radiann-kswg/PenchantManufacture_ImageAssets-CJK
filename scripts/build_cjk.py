"""PenchantManufacture-CJK ビルド（欧文 OTF ＋ Illustrator .ai → SVG → OTF → CJK decal PNG）。

本家スクリプト（``.EN-original/scripts``）を import して再利用し、CJK 側の差分だけをここに置く:

    1. latin   本家 ``extract_glyphs.extract_all`` で OTF を SVG 化（本家の送り幅のまま）
    2. cjk     ``extract_ai_glyphs`` で .ai アートボードを SVG 化（送り幅 = インク幅＋左右の余白）
    3. font    ``build_font`` でプロポーショナル OTF（dist/fonts/）を生成し検証する
    4. decal   本家 ``generate_decal`` の render を CJK グリフだけに適用（5 スキーム）
    5. weekday 曜日漢字 7 字を曜日配色（docs/WEEKDAY_COLORING_PLAN.md）でデカール化
    6. previews README 用プレビュー（docs/previews/hero.png, glyphset.png）

使い方（Windows は ``py -3.14``。libcairo が無ければ ``$env:CAIRO_DLL_DIR`` で DLL の場所を渡す。
macOS は venv の ``python`` に読み替え、Homebrew の libcairo は
``DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib`` で見つけさせる）:
    py -3.14 scripts/build_cjk.py
    py -3.14 scripts/build_cjk.py --no-decal        # SVG と OTF だけ更新
    py -3.14 scripts/build_cjk.py --no-font         # OTF を作らない（skia-pathops 未導入時）
    py -3.14 scripts/build_cjk.py --font ... --ai ...
"""
from __future__ import annotations

import os
import sys
from pathlib import Path

import click

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".EN-original" / "scripts"))
sys.path.insert(0, str(ROOT / "scripts"))
# Windows: cairosvg（本家 decal）が使う libcairo の DLL は pip では入らない。
# 手元にある DLL のディレクトリ（例: KiCad の bin）を CAIRO_DLL_DIR で渡す。
if os.environ.get("CAIRO_DLL_DIR"):
    os.environ["PATH"] = os.environ["CAIRO_DLL_DIR"] + os.pathsep + os.environ["PATH"]

import extract_glyphs as eg  # noqa: E402  本家
import generate_decal as gd  # noqa: E402  本家
import extract_ai_glyphs as ai  # noqa: E402
import metrics  # noqa: E402
import build_font  # noqa: E402

FONT = ROOT / "_original-fonts" / "penchant-manufacture_v4.0-release" / "PenchantManufacture.otf"
SRC = ROOT / "src" / "glyphs"
DIST = ROOT / "dist" / "glyphs_decal"
DIST_SQUARE = ROOT / "dist" / "glyphs_decal_square"
ALIASES = ROOT / "docs" / "glyph_aliases.json"


# 曜日配色（docs/WEEKDAY_COLORING_PLAN.md）: 字 → (塗り, 縁取り)
WEEKDAY: dict[str, tuple[str, str]] = {
    "日": ("#FF0033", "#990000"),
    "月": ("#9933FF", "#660099"),
    "火": ("#FF6600", "#993300"),
    "水": ("#99CCCC", "#336666"),
    "木": ("#00CC99", "#006633"),
    "金": ("#FFFF99", "#996600"),
    "土": ("#3366CC", "#003366"),
}


def _rgb(hex_color: str) -> tuple[int, int, int]:
    return tuple(int(hex_color[i:i + 2], 16) for i in (1, 3, 5))  # type: ignore[return-value]


def decal(sources: list[Path], schemes: dict[str, gd.Scheme]) -> int:
    """本家 render をそのまま使い、指定グリフだけをデカール化する（描画一致統合は行わない）。"""
    count = 0
    for key, scheme in schemes.items():
        print(f"[{key}] {scheme.label} → {DIST / key}")
        for svg in sources:
            img = gd.render(gd.load_mask(svg), scheme, gd._seed_for(svg.stem + key))
            gd._save_all_sizes(img, DIST / key, svg.stem, gd.frame_box(svg),
                               square_dir=DIST_SQUARE / key)
            count += 1
    return count


def build(font_path: Path, ai_path: Path, with_decal: bool, with_font: bool = True) -> None:
    print("== 1/6 latin: OTF → SVG")
    latin = eg.extract_all(font_path, SRC, aliases_path=ALIASES, prune=False,
                           variant_fonts=eg.VARIANT_FONTS)
    print("\n== 2/6 cjk: .ai → SVG")
    cjk = ai.extract_all(ai_path, SRC)
    keep = {p.stem for p in latin + cjk}
    for stale in SRC.glob("char_*.svg"):
        if stale.stem not in keep:
            stale.unlink()
            print(f"  旧 SVG を削除: {stale.name}")
    _selfcheck(cjk)
    if with_font:
        print("\n== 3/6 font: OTF（本家 CFF 複製 ＋ CJK SVG → skia-pathops）")
        otf = build_font.build(font_path, SRC, build_font.OUT_DIR)
        build_font.check(otf, font_path, SRC)
    if not with_decal:
        return

    print("\n== 4/6 decal: CJK グリフ × 5 スキーム")
    stems = {p.stem for p in cjk}
    for stale in (*DIST.rglob("char_uni*.png"), *DIST_SQUARE.rglob("char_uni*.png")):
        if stale.stem.rsplit("_", 1)[0] not in stems:    # char_uniXXXX_XXXX_<size>
            stale.unlink()
            print(f"  旧 PNG を削除: {stale.relative_to(ROOT)}")
    n = decal(cjk, gd.SCHEMES)
    print("\n== 5/6 weekday: 曜日配色")
    by_char = {chr(int(p.stem[8:12], 16)): p for p in cjk}   # char_uniXXXX_XXXX
    for char, (fill, edge) in WEEKDAY.items():
        if char not in by_char:
            print(f"  WARN: {char} の SVG がありません")
            continue
        scheme = gd.Scheme(f"曜日 {char}", "mono", _rgb(fill), _rgb(fill), _rgb(edge), _rgb(edge),
                           _rgb(edge), grain=0.0)
        n += decal([by_char[char]], {"weekday": scheme})
    print("\n== 6/6 previews: README 用プレビュー")
    import build_previews_cjk  # noqa: E402  dist が揃ってから import
    build_previews_cjk.build()
    n_variant = len(build_font.variants())
    print(f"\n完了: 欧文 {len(latin) - n_variant} 字（＋別字形 {n_variant} 点）/ CJK {len(cjk)} 字 / decal {n} 点")


def _selfcheck(cjk: list[Path]) -> None:
    """壊れたら即わかる最小チェック: 半角カナと全角かなの送り幅がインク幅＋左右の余白か。"""
    scale = ai.VIEWBOX / ai.UPM
    # ｱ はインク 7mm、い はインク 8mm（原本の設計値）
    for stem, ink_mm in (("char_uniFF71_FF71", 7.0), ("char_uni3044_3044", 8.0)):
        path = SRC / f"{stem}.svg"
        assert path.exists(), f"{stem} が生成されていません（GRID を確認）"
        x0, x1, _, _ = map(float, gd._FRAME_RE.search(path.read_text(encoding="utf-8")).groups())
        want = metrics.cjk_advance(ink_mm * metrics.UNITS_PER_MM)
        assert abs((x1 - x0) - want * scale) < 0.01, f"{stem} の送り幅が {want}u ではありません"


@click.command()
@click.option("--font", "font_path", default=str(FONT), show_default=True, help="欧文 OTF")
@click.option("--ai", "ai_path", default=str(ai.AI_PATH), show_default=True, help="CJK .ai 原本")
@click.option("--no-decal", is_flag=True, help="SVG と OTF のみ更新（PNG を生成しない）")
@click.option("--no-font", is_flag=True, help="OTF を生成しない")
def main(font_path: str, ai_path: str, no_decal: bool, no_font: bool) -> None:
    """欧文 OTF と Illustrator 原本からグリフ SVG・OTF・CJK デカール PNG を生成します。"""
    build(Path(font_path), Path(ai_path), with_decal=not no_decal, with_font=not no_font)


if __name__ == "__main__":
    main()
