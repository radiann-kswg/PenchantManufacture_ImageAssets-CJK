"""プロポーショナル OTF（PenchantManufacture CJK）を fontTools で直接組む。

    欧文  本家 OTF（v4.0-release）の CFF アウトラインと送り幅をそのまま複製する
          （SVG を経由しないので字形の劣化がない）。GPOS kern も本家のものを持ち込む。
    CJK   src/glyphs/char_uni*.svg（evenodd）を読み、skia-pathops で向きを正規化
          （evenodd → nonzero、重なり除去）してから CFF 化する。送り幅は SVG の frame
          （インク幅＋左右 metrics.SIDE_BEARING）。
    追加  .notdef（中空矩形）、U+3000 全角スペース（metrics.FULLWIDTH_SPACE_ADVANCE）。
          本家の advance 0 の制御グリフ（.null / CR / LF）は持ち込まない。
    別字形 本家のバリアント OTF（extract_glyphs.VARIANT_FONTS）の字形を、cmap に載せない
          グリフ（``zero.numeral`` 等）として欧文と同じく複製し、GSUB の文体セット
          ``ss01`` で既定字から切り換えられるようにする。

メトリクス（unitsPerEm 1000、win 帯 793/198、hhea・typo 660/−400、capHeight 661、
xHeight 462）は本家の値をそのまま使う（scripts/metrics.py）。head の created/modified は固定値なので、字形を変えなければ再ビルドは
バイト一致する（PNG と同じく、字形が変わったときだけ dist/fonts/ をコミットする）。

使い方（Windows は ``py -3.14``、macOS は venv の ``python``。libcairo は不要）:
    py -3.14 scripts/build_font.py              # dist/fonts/PenchantManufactureCJK-Regular.otf
    py -3.14 scripts/build_font.py --ttf        # TTF も併せて出力（直線のみなので無劣化）
    py -3.14 scripts/build_font.py --verify-only
通常は scripts/build_cjk.py のステップ 3/6 として実行される。
"""
from __future__ import annotations

import contextlib
import io
import re
import sys
import tempfile
from pathlib import Path
from typing import NamedTuple

import click
import numpy as np
import pathops
from fontTools import ttLib
from fontTools.feaLib.builder import addOpenTypeFeaturesFromString
from fontTools.fontBuilder import FontBuilder
from fontTools.misc.timeTools import timestampFromString
from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.recordingPen import RecordingPen, replayRecording
from fontTools.pens.reverseContourPen import ReverseContourPen
from fontTools.pens.t2CharStringPen import T2CharStringPen
from fontTools.pens.transformPen import TransformPen
from fontTools.pens.ttGlyphPen import TTGlyphPen
from fontTools.svgLib.path.parser import parse_path
from scipy.ndimage import binary_erosion

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / ".EN-original" / "scripts"))
sys.path.insert(0, str(ROOT / "scripts"))

import metrics as m  # noqa: E402

FONT = ROOT / "_original-fonts" / "penchant-manufacture_v4.0-release" / "PenchantManufacture.otf"
SRC = ROOT / "src" / "glyphs"
OUT_DIR = ROOT / "dist" / "fonts"

# ── 名前・版（docs/HANDOFF_PHASE2.md §4 で確定） ──
FAMILY = "PenchantManufacture CJK"
STYLE = "Regular"
PS_NAME = "PenchantManufactureCJK-Regular"
VERSION = "0.3.0"                     # 字形を足したら上げる（0.3.0: 原本 v4.0.2 でプロポーショナル化）
COPYRIGHT = "© RadianN_kswg / ラジアン（柏木主税）"
DESIGNER = "RadianN_kswg"
URL = "https://www.numbertales-radiann.net"
LICENSE_TEXT = ("Creative Commons Attribution 4.0 International (CC BY 4.0). "
                "Attribution: RadianN_kswg. Embedding in software, documents and web pages "
                "is permitted; keep the author credit and a link to the license.")
LICENSE_URL = "https://creativecommons.org/licenses/by/4.0/"
BUILD_TIME = "Sun Dec 06 00:00:00 2026"   # head.created / modified（再現性のため固定）

DROP_GLYPHS = frozenset({".null", "controlLF", "controlCR"})   # advance 0 の制御グリフ
FULLWIDTH_SPACE = 0x3000

# 別字形へ切り換える OpenType 機能（文体セット 1）。対象は本家 extract_glyphs.VARIANT_FONTS が正
VARIANT_FEATURE = "ss01"
VARIANT_FEATURE_NAME = "Numeral zero"

_TX_RE = re.compile(r'transform="matrix\(([-\d.]+),0,0,([-\d.]+),([-\d.]+),([-\d.]+)\)"')
_FRAME_RE = re.compile(r"<!-- frame x=([-\d.]+),([-\d.]+) y=([-\d.]+),([-\d.]+) -->")
_PATH_RE = re.compile(r'<path d="([^"]+)"')
# CJK の SVG ステム（char_uni3046_3046）。欧文の char_union_222A 等と区別する
_CJK_STEM_RE = re.compile(r"^char_uni([0-9A-F]{4})_\1$")


def cjk_codepoint(stem: str) -> int | None:
    """CJK ステムならコードポイント、欧文ステムなら None。"""
    mt = _CJK_STEM_RE.match(stem)
    return int(mt.group(1), 16) if mt else None


class Glyph(NamedTuple):
    """フォントに載せる 1 グリフ（アウトラインはフォント座標の RecordingPen 記録）。"""

    name: str
    advance: int
    outline: list
    exact: bool = True   # True: 座標を丸めない（本家 OTF 複製）。CJK は mm 由来なので整数へ丸める

    def bounds(self) -> tuple[float, float, float, float] | None:
        pen = BoundsPen(None)
        replayRecording(self.outline, pen)
        return pen.bounds


# ── グリフの収集 ──

def _copy(tt: ttLib.TTFont, glyph_set, name: str, out_name: str) -> Glyph:
    """本家の 1 グリフを送り幅・座標とも変えずに複製する。"""
    rec = RecordingPen()
    glyph_set[name].draw(rec)
    return Glyph(out_name, tt["hmtx"].metrics[name][0], rec.value)


def latin_glyphs(font_path: Path) -> tuple[list[Glyph], dict[int, str]]:
    """本家 OTF の全グリフを複製する（cmap もそのまま継承）。"""
    tt = ttLib.TTFont(str(font_path))
    glyph_set = tt.getGlyphSet()
    glyphs = [_copy(tt, glyph_set, name, name) for name in tt.getGlyphOrder()
              if name != ".notdef" and name not in DROP_GLYPHS]
    cmap = {cp: g for cp, g in tt.getBestCmap().items() if g not in DROP_GLYPHS}
    return glyphs, cmap


class Variant(NamedTuple):
    """別字形 1 点（本家 extract_glyphs.VARIANT_FONTS の 1 行に対応）。"""

    stem: str            # SVG のステム（char_zero_numeral_0030）
    base: str            # 既定字のグリフ名（zero）
    name: str            # 別字形のグリフ名（zero.numeral）。cmap には載せない
    font: ttLib.TTFont   # 字形の出どころ（本家のバリアント OTF）


def variants() -> list[Variant]:
    """本家が同梱する別字形の一覧（SVG 抽出と OTF 生成が同じ表を使う）。"""
    import extract_glyphs as eg  # noqa: E402  本家
    fonts: dict[Path, ttLib.TTFont] = {}
    out: list[Variant] = []
    for path, cp, vname in eg.VARIANT_FONTS:
        tt = fonts.setdefault(path, ttLib.TTFont(str(path)))
        base = tt.getBestCmap()[cp]
        out.append(Variant(f"char_{eg._agl_name(cp, base)}_{vname}_{cp:04X}", base, f"{base}.{vname}", tt))
    return out


def variant_glyphs() -> list[Glyph]:
    """別字形をバリアント OTF から複製する（送り幅もバリアント OTF の実メトリクス）。"""
    return [_copy(v.font, v.font.getGlyphSet(), v.base, v.name) for v in variants()]


def cjk_outline(svg_text: str) -> tuple[int, list]:
    """CJK SVG（evenodd）→ (送り幅 u, nonzero 化したフォント座標アウトライン)。

    SVG px → u は ``u_x = (px_x − X0) / SCALE``、``u_y = WIN_TOP − px_y / SCALE``
    （X0 は ``<!-- frame -->`` の枠左端）。向きの正規化は skia-pathops に任せる
    （PyMuPDF 由来の矩形は周り方が当てにならないため、SVG 側は evenodd で逃げている）。
    """
    a, _, e, f = map(float, _TX_RE.search(svg_text).groups())
    x0, x1, _, _ = map(float, _FRAME_RE.search(svg_text).groups())
    cell = round((x1 - x0) / m.SCALE)
    path = pathops.Path()
    tpen = TransformPen(path.getPen(),
                        (a / m.SCALE, 0, 0, -a / m.SCALE, (e - x0) / m.SCALE, m.WIN_TOP - f / m.SCALE))
    for d in _PATH_RE.findall(svg_text):
        parse_path(d, tpen)
    path.fillType = pathops.FillType.EVEN_ODD
    path.simplify(fix_winding=True)          # → nonzero（外周が反時計回り = CFF 規約）
    rec = RecordingPen()
    path.draw(rec)
    return cell, rec.value


def cjk_glyphs(src_dir: Path) -> tuple[list[Glyph], dict[int, str]]:
    """``src/glyphs/char_uniXXXX_XXXX.svg`` を全部読む（欧文 SVG は使わない）。"""
    glyphs: list[Glyph] = []
    cmap: dict[int, str] = {}
    for svg in sorted(src_dir.glob("char_uni*.svg")):
        cp = cjk_codepoint(svg.stem)
        if cp is None:
            continue
        cell, outline = cjk_outline(svg.read_text(encoding="utf-8"))
        name = f"uni{cp:04X}"
        glyphs.append(Glyph(name, cell, outline, exact=False))
        cmap[cp] = name
    return glyphs, cmap


def notdef_glyph() -> Glyph:
    """中空矩形（外周は反時計回り、内周は時計回り）。"""
    rec = RecordingPen()
    for (x0, y0, x1, y1), reverse in (((50, -150, 446, 745), False), ((110, -90, 386, 685), True)):
        pts = [(x0, y0), (x1, y0), (x1, y1), (x0, y1)]
        if reverse:
            pts.reverse()
        rec.moveTo(pts[0])
        for p in pts[1:]:
            rec.lineTo(p)
        rec.closePath()
    return Glyph(".notdef", 496, rec.value)


def collect(font_path: Path, src_dir: Path) -> tuple[list[Glyph], dict[int, str]]:
    """グリフ順: .notdef → 本家順の欧文 → U+3000 → CJK（コードポイント順）→ 別字形（cmap 無し）。"""
    latin, cmap = latin_glyphs(font_path)
    cjk, cjk_cmap = cjk_glyphs(src_dir)
    assert FULLWIDTH_SPACE not in cmap and not (set(cmap) & set(cjk_cmap)), "cmap が衝突"
    cmap.update(cjk_cmap)
    cmap[FULLWIDTH_SPACE] = "uni3000"
    return [notdef_glyph(), *latin, Glyph("uni3000", m.FULLWIDTH_SPACE_ADVANCE, []), *cjk, *variant_glyphs()], cmap


# ── フォントの組み立て ──

def build(font_path: Path = FONT, src_dir: Path = SRC, out_dir: Path = OUT_DIR,
          ttf: bool = False) -> Path:
    """OTF（``ttf=True`` なら TTF）を ``out_dir`` へ書き出し、そのパスを返す。"""
    glyphs, cmap = collect(font_path, src_dir)
    order = [g.name for g in glyphs]
    fb = FontBuilder(m.UPM, isTTF=ttf)
    fb.setupGlyphOrder(order)
    fb.setupCharacterMap(cmap)

    if ttf:
        glyf = {}
        for g in glyphs:
            pen = TTGlyphPen(None)
            replayRecording(g.outline, ReverseContourPen(pen))   # TrueType は外周時計回り
            glyf[g.name] = pen.glyph()
        fb.setupGlyf(glyf)
    else:
        charstrings = {}
        for g in glyphs:
            pen = T2CharStringPen(g.advance, None, roundTolerance=0 if g.exact else 0.5)
            replayRecording(g.outline, pen)
            charstrings[g.name] = pen.getCharString()
        fb.setupCFF(PS_NAME, {
            # CFF の文字列は latin-1 限定なので日本語を含む COPYRIGHT は name テーブルだけに置く
            "version": VERSION, "Notice": f"© {DESIGNER}", "FullName": f"{FAMILY} {STYLE}",
            "FamilyName": FAMILY, "Weight": STYLE, "isFixedPitch": 0,
            "UnderlinePosition": -100, "UnderlineThickness": 50,
        }, charstrings, {})

    bounds = [b for g in glyphs if (b := g.bounds())]
    xmin, ymin = min(b[0] for b in bounds), min(b[1] for b in bounds)
    xmax, ymax = max(b[2] for b in bounds), max(b[3] for b in bounds)
    fb.setupHorizontalMetrics({g.name: (g.advance, round(b[0]) if (b := g.bounds()) else 0)
                               for g in glyphs})
    fb.setupHorizontalHeader(ascent=m.TYPO_ASCENDER, descent=m.TYPO_DESCENDER)
    fb.setupNameTable({
        "copyright": COPYRIGHT, "familyName": FAMILY, "styleName": STYLE,
        "uniqueFontIdentifier": f"{VERSION};{PS_NAME}", "fullName": f"{FAMILY} {STYLE}",
        "version": f"Version {VERSION}", "psName": PS_NAME,
        "manufacturer": DESIGNER, "designer": DESIGNER, "vendorURL": URL, "designerURL": URL,
        "description": "PenchantManufacture with kana and kanji (proportional).",
        "licenseDescription": LICENSE_TEXT, "licenseInfoURL": LICENSE_URL,
    }, mac=False)
    fb.setupOS2(version=4, usWeightClass=400, usWidthClass=5, fsType=0,
                sTypoAscender=m.TYPO_ASCENDER, sTypoDescender=m.TYPO_DESCENDER, sTypoLineGap=0,
                usWinAscent=m.WIN_TOP, usWinDescent=-m.WIN_BOTTOM, fsSelection=0x40,
                sxHeight=m.X_HEIGHT, sCapHeight=m.CAP_HEIGHT)
    os2 = fb.font["OS/2"]
    os2.panose.bFamilyType = 2                                     # Text & Display
    os2.recalcAvgCharWidth(fb.font)
    os2.recalcUnicodeRanges(fb.font)
    os2.ulCodePageRange1 = 0b111 | (1 << 17)                      # Latin1/2・Cyrillic ＋ JIS(932)
    os2.ulCodePageRange2 = 0
    fb.setupPost(keepGlyphNames=ttf, isFixedPitch=0)
    ts = timestampFromString(BUILD_TIME)
    fb.setupHead(unitsPerEm=m.UPM, fontRevision=float(VERSION.rsplit(".", 1)[0]), flags=3,
                 created=ts, modified=ts, xMin=round(xmin), yMin=round(ymin),
                 xMax=round(xmax), yMax=round(ymax))
    fb.setupMaxp()
    # 別字形は cmap に載せず、文体セットで既定字から切り換える
    subs = "\n".join(f"    sub {v.base} by {v.name};" for v in variants())
    addOpenTypeFeaturesFromString(fb.font, (
        "languagesystem DFLT dflt;\nlanguagesystem latn dflt;\n"
        f"feature {VARIANT_FEATURE} {{\n"
        f'    featureNames {{ name "{VARIANT_FEATURE_NAME}"; }};\n{subs}\n'
        f"}} {VARIANT_FEATURE};\n"), tables={"GSUB"})
    fb.font["GPOS"] = ttLib.TTFont(str(font_path))["GPOS"]     # 欧文の kern は本家のまま

    out_dir.mkdir(parents=True, exist_ok=True)
    out = out_dir / f"{PS_NAME}.{'ttf' if ttf else 'otf'}"
    fb.save(str(out))
    print(f"  {out.relative_to(ROOT)}: {len(glyphs)} グリフ / cmap {len(cmap)} / {out.stat().st_size:,} bytes")
    return out


# ── 検証 ──

def _svg_contours(svg_text: str) -> list[np.ndarray]:
    """SVG の全 <path> を transform 適用済みの px 座標の閉多角形へ（直線のみが前提）。"""
    a, d_, e, f = map(float, _TX_RE.search(svg_text).groups())
    rec = RecordingPen()
    tpen = TransformPen(rec, (a, 0, 0, d_, e, f))
    for d in _PATH_RE.findall(svg_text):
        parse_path(d, tpen)
    contours: list[list[tuple[float, float]]] = []
    for op, args in rec.value:
        if op == "moveTo":
            contours.append([args[0]])
        elif op == "lineTo":
            contours[-1].append(args[0])
        elif op in ("closePath", "endPath"):
            continue
        else:
            raise AssertionError(f"直線以外のセグメント {op} は想定外")
    return [np.asarray(c, dtype=float) for c in contours if len(c) >= 3]


def _raster(contours: list[np.ndarray], size: int, nonzero: bool, scale: float = 2.0) -> np.ndarray:
    """走査線の winding 数で塗りを求める（nonzero / evenodd を厳密に区別する）。"""
    w = h = int(size * scale)
    diff = np.zeros((h, w + 1), np.int32)
    ys = np.arange(h) + 0.5
    for poly in contours:
        p = poly * scale
        for (x0, y0), (x1, y1) in zip(p, np.roll(p, -1, axis=0)):
            if y0 == y1:
                continue
            rows = np.nonzero((ys >= min(y0, y1)) & (ys < max(y0, y1)))[0]
            xs = x0 + (ys[rows] - y0) * (x1 - x0) / (y1 - y0)
            cols = np.clip(np.floor(xs - 0.5).astype(int) + 1, 0, w)
            np.add.at(diff, (rows, cols), 1 if y1 > y0 else -1)
    wind = np.cumsum(diff, axis=1)[:, :w]
    return wind != 0 if nonzero else (wind & 1) != 0


def _latin_stems(src_dir: Path) -> set[str]:
    return {p.stem for p in src_dir.glob("char_*.svg") if cjk_codepoint(p.stem) is None}


def verify(otf_path: Path, font_path: Path = FONT, src_dir: Path = SRC) -> list[str]:
    """フォントを開き直して契約を検査し、問題の一覧を返す（空なら合格）。

    1. 欧文と別字形の advance が本家と一致、CJK の advance = インク幅＋左右の余白、
       post.isFixedPitch が 0、GPOS が本家と同じ kern を持つ
    2. cmap: 本家の全コードポイント（制御グリフ除く）＋ src の CJK ＋ U+3000
    3. 欧文: 本家 extract_glyphs で OTF から SVG を再抽出し、src/glyphs の欧文 SVG と
       frame・アウトライン座標が一致（SVG を経由せず複製した字形の検算）。
       別字形（cmap 無し）も同じ照合に載せ、GSUB ``ss01`` が既定字 → 別字形だけを持つことを確かめる
    4. CJK: 再抽出 SVG（nonzero）と src の SVG（evenodd）のラスタが一致（穴の埋まりを検出）
    """
    import extract_glyphs as eg  # noqa: E402  本家
    problems: list[str] = []
    tt = ttLib.TTFont(str(otf_path))
    cmap = tt.getBestCmap()
    hmtx = tt["hmtx"].metrics

    home_tt = ttLib.TTFont(str(font_path))
    want_adv = {g: adv for g, (adv, _) in home_tt["hmtx"].metrics.items() if g in hmtx and g != ".notdef"}
    want_adv |= {v.name: v.font["hmtx"].metrics[v.base][0] for v in variants()}
    glyph_set = tt.getGlyphSet()
    for g in hmtx:
        if g.startswith("uni") and len(g) == 7 and g != "uni3000" and g not in want_adv:
            pen = BoundsPen(glyph_set)
            glyph_set[g].draw(pen)
            want_adv[g] = m.cjk_advance(pen.bounds[2] - pen.bounds[0])
    bad = {g: (hmtx[g][0], adv) for g, adv in want_adv.items() if abs(hmtx[g][0] - adv) > 1}
    if bad:
        problems.append(f"advance が期待値でないグリフ（実際, 期待）: {dict(list(bad.items())[:10])}")
    if tt["post"].isFixedPitch:
        problems.append("post.isFixedPitch が 1")
    kern = lambda f: f["GPOS"].table.LookupList.Lookup[0].SubTable[0].Coverage.glyphs  # noqa: E731
    if "GPOS" not in tt or sorted(kern(tt)) != sorted(kern(home_tt)):
        problems.append("GPOS kern が本家と一致しない")

    home = home_tt.getBestCmap()
    want = {cp for cp, g in home.items() if g not in DROP_GLYPHS}
    want |= {cp for p in src_dir.glob("char_uni*.svg") if (cp := cjk_codepoint(p.stem))} | {FULLWIDTH_SPACE}
    if set(cmap) != want:
        problems.append(f"cmap の過不足: 不足 {sorted(want - set(cmap))[:10]} 余分 {sorted(set(cmap) - want)[:10]}")

    with tempfile.TemporaryDirectory() as tmp:
        tmp_dir = Path(tmp)
        with contextlib.redirect_stdout(io.StringIO()):
            produced = eg.extract_all(otf_path, tmp_dir, aliases_path=tmp_dir / "aliases.json", prune=False)
        got = {p.stem: p.read_text(encoding="utf-8") for p in produced}
    # 別字形は cmap に無いので本家の再抽出には出てこない。OTF のグリフから同じ関数で SVG 化して比べる
    fit = eg.metrics_fit(tt["OS/2"], m.UPM, m.VIEWBOX)
    subs = {k: v for lookup in (tt["GSUB"].table.LookupList.Lookup if "GSUB" in tt else ())
            for st in lookup.SubTable for k, v in getattr(st, "mapping", {}).items()}
    feats = {r.FeatureTag for r in tt["GSUB"].table.FeatureList.FeatureRecord} if "GSUB" in tt else set()
    if feats != {VARIANT_FEATURE}:
        problems.append(f"GSUB の feature が {{{VARIANT_FEATURE}}} でない: {sorted(feats)}")
    variant_stems = set()
    for v in variants():
        variant_stems.add(v.stem)
        if subs.get(v.base) != v.name or v.name not in glyph_set:
            problems.append(f"{v.name}: {VARIANT_FEATURE} の置換 {v.base} → {v.name} が無い")
            continue
        got[v.stem] = eg.extract_glyph_svg(v.name, glyph_set, hmtx, fit, m.UPM, m.VIEWBOX, "")
    if _latin_stems(src_dir) != {s for s in got if cjk_codepoint(s) is None}:
        problems.append("再抽出した欧文 SVG の集合が src/glyphs と一致しない")
    if len(subs) != len(variant_stems):
        problems.append(f"GSUB の置換が別字形の表と一致しない: {subs}")
    for stem, mine in sorted(got.items()):
        src = src_dir / f"{stem}.svg"
        if not src.exists():
            problems.append(f"{stem}: src/glyphs に無い")
            continue
        ref = src.read_text(encoding="utf-8")
        if cjk_codepoint(stem) is None and _FRAME_RE.search(mine).group(0) != _FRAME_RE.search(ref).group(0):
            problems.append(f"{stem}: frame が不一致 {_FRAME_RE.search(mine).group(0)}")
        elif _FRAME_RE.search(mine).groups()[2:] != _FRAME_RE.search(ref).groups()[2:]:
            problems.append(f"{stem}: frame の y が不一致 {_FRAME_RE.search(mine).group(0)}")
        a, b = _svg_contours(mine), _svg_contours(ref)
        if cjk_codepoint(stem) is not None:
            xor = _raster(a, m.VIEWBOX, nonzero=True) ^ _raster(b, m.VIEWBOX, nonzero=False)
            if binary_erosion(xor, iterations=1).any():
                problems.append(f"{stem}: CJK のラスタが SVG と不一致 {xor.mean():.3%}（向き・穴を確認）")
        else:
            same = len(a) == len(b) and all(
                len(x) == len(y) and np.abs(x - y).max() < 0.02 for x, y in zip(a, b))
            if not same:
                problems.append(f"{stem}: 欧文アウトラインが SVG と不一致")

    return problems


def check(otf_path: Path, font_path: Path = FONT, src_dir: Path = SRC) -> None:
    problems = verify(otf_path, font_path, src_dir)
    for p in problems:
        print(f"  NG: {p}")
    if problems:
        raise SystemExit(f"検証 NG {len(problems)} 件: {otf_path}")
    print(f"  検証 OK: advance・kern・cmap・欧文アウトライン・別字形（{VARIANT_FEATURE}）・CJK ラスタ ({otf_path.name})")


@click.command()
@click.option("--font", "font_path", default=str(FONT), show_default=True, help="本家 OTF")
@click.option("--src", "src_dir", default=str(SRC), show_default=True, help="グリフ SVG のディレクトリ")
@click.option("--out-dir", default=str(OUT_DIR), show_default=True)
@click.option("--ttf", is_flag=True, help="TTF も出力する")
@click.option("--verify-only", is_flag=True, help="生成せず既存の OTF を検証する")
def main(font_path: str, src_dir: str, out_dir: str, ttf: bool, verify_only: bool) -> None:
    """本家 OTF とグリフ SVG から PenchantManufacture CJK の OTF を生成・検証します。"""
    fp, sd, od = Path(font_path), Path(src_dir), Path(out_dir)
    if verify_only:
        check(od / f"{PS_NAME}.otf", fp, sd)
        return
    out = build(fp, sd, od)
    check(out, fp, sd)
    if ttf:
        build(fp, sd, od, ttf=True)


if __name__ == "__main__":
    main()
