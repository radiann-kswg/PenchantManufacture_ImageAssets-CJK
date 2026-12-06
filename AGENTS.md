# AGENTS.md — PenchantManufacture-CJK 共通エージェント指示書

このファイルは **Codex**、**Claude Code**、**GitHub Copilot** が共有する
PenchantManufacture-CJK リポジトリ固有指示の **唯一の正（SSOT）** です。
`CLAUDE.md` は `@AGENTS.md` の参照入口であり、詳細指示を重複記載しません。

---

## プロジェクト概要

**PenchantManufacture フォント収録グリフ／図柄アセットの CJK 対応（かな等）を
制作する公開リポジトリ** です。収録字・仕様とも alpha 段階で、今後変わりえます。
オリジナルリポジトリ（PenchantManufacture_ImageAssets）はサブモジュール
`.EN-original/` として取得し、設計思想・命名規則・ビルドフロー・技術方針は
**`.EN-original/AGENTS.md` に準拠** します。本ファイルには CJK 固有の差分のみを記載します。

**著作権者**: RadianN_kswg / ラジアン（柏木主税）
**ライセンス**: **CC BY 4.0**（本家と同一。由来を問わず一律。[LICENSE](LICENSE) が正）
**リポジトリ名**: GitHub `radiann-kswg/PenchantManufacture_ImageAssets-CJK`
（2026-09-14 に `PenchantManufacture-CJK` から改称。本家 `PenchantManufacture_ImageAssets` と系列名を揃えた）

- **ローカルの作業フォルダ名は `PenchantManufacture-CJK` のまま**にする
  （`scripts/fusion/` に残る絶対パスがこのフォルダ名を前提にしているため）。
- **製品名としての `PenchantManufacture-CJK` は改称しない**。README の見出し・LICENSE の表題・
  SVG の `<title>`・プレビューの表記は従来どおり（フォント名は等幅版 `PenchantManufacture CJK Mono` v0.2.0（凍結）と、プロポーショナル版 `PenchantManufacture CJK` の 2 本。「メトリクス契約」）。
- clone 済みのコンピュータでは `git remote set-url origin` を新 URL に更新する
  （GitHub 側のリダイレクトは残るが、明示的に付け替える）。

- **公開・alpha 運用（2026-09-14 に public 化）**: GitHub 上は public。README・AGENTS.md・
  `docs/` は**第三者が読む公開資料**として書く（社内メモ的な書き方・未整理のメモを残さない）。
  収録字や仕様が変わりうる段階であることは README の「状態」で明示する。
  クレジットの保持義務は本家と同一。

---

## 頒布・ライセンス方針

**本リポジトリの成果物は、本家由来／CJK 拡張の区別なく一律 CC BY 4.0。**

- **方針変更（2026-09-08）**: 旧版は 2 区分（本家由来 = CC BY 4.0 / CJK 拡張 =
  All Rights Reserved・1 部 500 円以上の有料頒布予定）だったが、等幅・全角版の想定用途が
  **ターミナルアプリ等へのソフトウェア埋め込み**であることを踏まえ、本家と同一の
  CC BY 4.0 に統一した。**有料頒布計画は撤回**。
- 由来の区別が不要になったため、`.EN-original/` 由来物と CJK 新規制作物を
  ライセンス上で切り分ける必要はない。プレビューと実用解像度の出し分けも不要
  （旧「実用解像度は頒布物にのみ同梱」の制約は撤廃）。
- **埋め込みの扱い**: フォントのアプリ・ドキュメント・Web への埋め込みを許諾する。
  CC BY はコピーレフトではないため埋め込み先へライセンスは伝播しない。
  ただし**著作者クレジットとライセンスへのリンクの表記義務は維持**されるので、
  埋め込む側はアプリの「ライセンス」「クレジット」画面等、合理的な方法で表示すること。
- 和文括弧の制作計画は `docs/GLYPH_EXTENSION_PLAN.md`（本家 B8 から移管）を参照。

> **参考（将来の再検討材料）**: フォントをソフトウェアへ埋め込む用途では
> **SIL Open Font License (OFL)** が業界標準で、埋め込み・バンドルの扱いが明文化されている。
> CC BY 4.0 でも埋め込みは可能だが、フォント特有の論点（Reserved Font Name、
> 埋め込み時の帰属表示の方法）は明文化されていない。本家との一貫性を優先して
> CC BY 4.0 を採用しているが、実際にソフトウェア頒布へ組み込む段階で
> **本家とセットでの OFL 移行**を再検討する余地がある（本家だけ／CJK だけの移行は
> 一貫性を壊すので不可）。

---

## 本家からの継承（サブモジュール）

```
PenchantManufacture-CJK/
├── README.md                ← 公開向け概要（プレビュー画像・収録グリフ・ビルド手順）
├── AGENTS.md                ← 本ファイル（CJK 固有差分の SSOT）
├── CLAUDE.md                ← Claude Code 互換入口（@AGENTS.md のみ）
├── .github/
│   └── copilot-instructions.md
├── .EN-original/            ← 【サブモジュール】PenchantManufacture_ImageAssets（読み取り専用）
├── _original-fonts/         ← 原本（読み取り専用、.gitignore 対象）
│   ├── penchant-manufacture_v4.0-release/PenchantManufacture.otf ← 欧文の正
│   └── .develop/
│       └── f-skt penchant-manufactuer-cjk_v4.0.2.ai      ← CJK 作字原本（アートボード2）
├── src/glyphs/              ← グリフ SVG（欧文 409 字＋数字 `0` `⁰` `₀` の別字形 3 点 ＋ CJK。scripts/build_cjk.py が生成）
├── dist/
│   ├── fonts/PenchantManufactureCJK-Regular.otf      ← プロポーショナル OTF（scripts/build_font.py が生成・検証）
│   ├── fonts/PenchantManufactureCJKMono-Regular.otf  ← 等幅 OTF v0.2.0（凍結。ビルドしない）
│   ├── glyphs_decal/{sumi,rust,hazard,patina,nickel,weekday}/  ← CJK デカール PNG（幅可変）
│   └── glyphs_decal_square/{同上}/                               ← 同・正方形（Discord）
├── docs/
│   ├── previews/                 ← hero.png / glyphset.png（build_cjk.py が自動生成。dist 更新時に同じコミットへ）
│   ├── HANDOFF_PHASE2.md         ← フェーズ2（等幅 OTF、v0.2.0 で凍結）の記録：当時の契約・決定事項・罠
│   ├── GLYPH_EXTENSION_PLAN.md   ← 和文括弧・約物の制作計画（本家 B8 から移管）
│   ├── WEEKDAY_COLORING_PLAN.md  ← 曜日漢字の配色（decal `weekday` バリアントの正）
│   └── glyph_aliases.json        ← 本家 extract が生成（自動生成・手編集禁止）
├── scripts/
│   ├── build_cjk.py            ← 一括ビルド（latin → cjk → font → decal → weekday → previews）
│   ├── build_font.py           ← OTF の生成と検証（本家 CFF 複製 ＋ CJK SVG → skia-pathops）
│   ├── metrics.py              ← メトリクス契約の定数と CJK の送り幅規則（SVG 抽出・OTF 生成が共用）
│   ├── extract_ai_glyphs.py    ← .ai → SVG（五十音グリッド `GRID` が SSOT）
│   ├── build_previews_cjk.py   ← README 用プレビュー（本家 build_previews を再利用）
│   ├── extract_dice_dxf.py     ← 旧経路: f3d → DXF（代替・温存）
│   └── fusion/                 ← 旧経路: Fusion 360 用スクリプト（代替・温存）
├── assets/                  ← 旧経路の f3d / DXF（代替・温存）
└── LICENSE                  ← CC BY 4.0（本家と同一・一律）
```

- `.EN-original/` 内のファイルは **変更禁止**（変更は本家リポジトリで行う）。
- 本家のスクリプト・仕様を参照する際は常にサブモジュール側のパスを読む。
- サブモジュール更新は `git submodule update --remote` ＋ 参照コミットの更新コミットで行う。

---

## 作字仕様の変更（2026-12-06）

- **原本**。`_original-fonts/.develop/f-skt penchant-manufactuer-cjk_v4.0.2.ai` のアートボード2を使用する。
- **送り幅**。英字と字形を合わせるため、等幅を廃止し、字ごとに送り幅を設定する。
- **主線の太さ**。全角文字は 3 mm、半角カナは 4 mm を設計値とする。
- **基準と適用範囲**。既存の全角カタカナを作字の基準とする。全角カタカナ・半角カナは既存の輪郭と配置を保持し、作字調整の対象をひらがな・漢字に限る。
- **ベースライン**。ひらがな・漢字の輪郭の下端を上げ、英字のベースラインに揃える。

v0.3.0 で上記に合わせて「メトリクス契約」と生成手順を改めた。原本は全角・半角とも 10mm ピッチに並び、
かな・漢字の下端が欧文のベースラインに揃っている（ビルド側で縦位置は動かさない）。

---

## メトリクス契約（2026-12-06 改定、v0.3.0）

v0.2.0 までの等幅契約（半角 496u／全角 992u）は「作字仕様の変更」に従い、今後の作字では使わない。
等幅版 `dist/fonts/PenchantManufactureCJKMono-Regular.otf`（family `PenchantManufacture CJK Mono`、v0.2.0）は
旧原本 `v4.alpha1` から作った版のまま**凍結**し、別フォントとして同梱を続ける（ビルドでは生成も上書きもしない。
旧原本は手元に残っていないので再生成もできない）。当時の契約と経緯は `docs/HANDOFF_PHASE2.md`。
以下はプロポーショナル版 `PenchantManufacture CJK` の契約。

| 項目 | 値 | 根拠 |
| --- | --- | --- |
| 単位 | 1mm = 66.1u（capHeight 661u = 欧文 .ai の大文字高 10mm） | 欧文 .ai の設計グリッド |
| 欧文の送り幅 | 本家 OTF の advance と GPOS kern をそのまま使う | 英字と字形を合わせる |
| CJK の送り幅 | **インク幅＋左右 30u**（`metrics.SIDE_BEARING`。約 0.45mm） | 本家の大文字 H・M の左右の余白 |
| 縦帯 | 本家 OS/2 win 帯 **[−198, 793]** を不変で使用（枠高 991u） | 本家「配置の基準」 |
| CJK の縦 | 原本の行上端 ↔ capHeight 661u。かな・漢字の下端はベースライン 0u | 作字側の設計（v4.0.2） |
| U+3000 | 661u（`metrics.FULLWIDTH_SPACE_ADVANCE`。原本の全角ピッチ 10mm） | — |

- SVG は本家と同じ 512 正方 viewBox・`<!-- frame x=.. y=.. -->` 付き。frame の x は送り幅の箱を
  キャンバス中央に置いたもの（本家 `extract_glyphs` と同じ）。欧文 SVG は本家 extract の出力そのまま。
- CJK の `<path>` は **`fill-rule="evenodd"`**。PyMuPDF が返す矩形（`re`）の向き情報は
  Illustrator 出力では当てにならず（ま・は・ほ と 日 で符号が矛盾）、nonzero だと穴が埋まる。
  抽出時に MuPDF が描いた原本ラスタと照合し、面で残る差があれば WARN を出す
  （`extract_ai_glyphs._verify`）。OTF 化では `build_font.cjk_outline` が skia-pathops で
  nonzero 化（向きの正規化）し、`build_font.verify` が OTF のラスタと SVG のラスタを照合する。
- 契約の数値（win 帯・capHeight・1mm=66.1u・CJK の余白）は **`scripts/metrics.py` が唯一の置き場**。
  SVG 抽出と OTF 生成が同じ値を読む。

### OTF（v0.3.0）

| 項目 | 値 |
| --- | --- |
| ファイル | `dist/fonts/PenchantManufactureCJK-Regular.otf`（OpenType/CFF）。git 追跡 |
| 名前 | family `PenchantManufacture CJK` / style `Regular` / PS 名 `PenchantManufactureCJK-Regular` / version `0.3.0`（`build_font.VERSION`。字形を足したら上げる） |
| 収録 | 本家 cmap 全部（advance 0 の `.null` `controlLF` `controlCR` は除く）＋ CJK（`src/glyphs/char_uniXXXX_XXXX.svg` 全部）＋ U+3000。`.notdef` は中空矩形。別字形 3 グリフは cmap に載せない（下の「別字形」行） |
| 欧文 | 本家 CFF の座標と advance を丸めずに複製。GPOS（kern）も本家のまま持ち込む |
| 別字形 | 数字 `0` `⁰` `₀` の **numeral 形**（斜線が縁から浮く）を `zero.numeral` `zerosuperior.numeral` `zeroinferior.numeral` として収録（cmap 無し、送り幅はバリアント OTF のまま）。GSUB **`ss01`**（文体セット 1、UI 名 `Numeral zero`、script `DFLT` `latn`）で既定字から切り換える。対象の表は本家 `extract_glyphs.VARIANT_FONTS` が正で、字形は `.EN-original/assets/fonts/PenchantManufacture-zero-numeral.otf` から複製する（`build_font.variants` / `_copy`）。`zero` feature は「スラッシュ付きゼロ」の意味が決まっていて、どちらの字形も斜線を持つので使わない |
| メトリクス | hhea・typo 660/−400、win 793/198、xAvgCharWidth は実測、`post.isFixedPitch=0` |
| 再現性 | `head.created/modified` を固定（`build_font.BUILD_TIME`）。字形を変えなければ再ビルドはバイト一致 → PNG と同じく字形変更時のみコミット |
| 検証 | `build_font.verify`: 欧文・別字形の advance が本家と一致／CJK の advance = インク幅＋60u（±1）／`isFixedPitch=0`／kern の対象が本家と一致／cmap の過不足／欧文を本家 `extract_glyphs` で再抽出して `src/glyphs` と frame・座標一致／GSUB が `ss01` の 3 置換だけ／CJK は winding ラスタで SVG と一致。NG があれば非 0 終了 |
| 未採用 | TTF の常時出力（`--ttf` で任意生成）、mac 名前レコード（name は Windows platform のみ） |

---

## 収録スコープ（2026-09-14 確定）

カスタム絵文字収録用のグリフは、**次の 7 カテゴリのいずれかに分類できる字だけ**を収録する。
どれにも当てはまらない字は、原本 `.ai` に描いても `GRID` の行文字列には足さない。

| # | カテゴリ | 判定 | 収録する字 |
| --- | --- | --- | --- |
| 1 | 平仮名 | Unicode U+3041–U+309F | 五十音・濁点／半濁点・小書き・`ゝゞ` など |
| 2 | 片仮名 | U+30A0–U+30FF ／ 半角 U+FF66–U+FF9F | 同上（半角カタカナを含む） |
| 3 | 記号 | `SCOPE_SYMBOL` | 和文括弧・約物 `「」『』【】〈〉《》〔〕、。・〜々`（[docs/GLYPH_EXTENSION_PLAN.md](docs/GLYPH_EXTENSION_PLAN.md) が計画の正） |
| 4 | 漢数字 | `SCOPE_KANJI["numeral"]` | `〇一二三四五六七八九十百千万億兆` ＋ 大字・異体 `零壱弐弍参肆伍陸漆捌玖拾佰仟萬爾` |
| 5 | カレンダー用漢字 | `SCOPE_KANJI["calendar"]` | `日月火水木金土年全祝春夏秋冬閏` |
| 6 | 干支 | `SCOPE_KANJI["sexagenary"]` | 十二支 `子丑寅卯辰巳午未申酉戌亥` ＋ 十干 `甲乙丙丁戊己庚辛壬癸` |
| 7 | 方角 | `SCOPE_KANJI["direction"]` | `東西南北天地中` |

- **実装側の正は `scripts/extract_ai_glyphs.py` の `SCOPE_SYMBOL` / `SCOPE_KANJI` と `scope_of()`**。
  1・2 は Unicode ブロックで判定するので字種表を持たない。3〜7 は字種表が収録可否そのもの。
- `GRID` の行文字列に表外の字があると **import 時に `SystemExit` で落ちる**（`_OUT_OF_SCOPE` の検査）。
  字を足すときは行文字列と字種表を同じコミットで更新する。
- `ー`(U+30FC) は片仮名ブロックなのでカテゴリ 2 として扱う（記号表には入れない）。
- 現行の収録字（かな・カタカナ・半角カタカナ・`日月火水木金土全年`）は 1・2・5 に収まる。
- 欧文 409 字は本家由来の別系統（そのまま同梱するだけ）なので、このスコープの対象外。
- 8 個目以降のカテゴリ（麻雀牌・将棋駒・元号など）の候補は
  [docs/GLYPH_EXTENSION_PLAN.md](docs/GLYPH_EXTENSION_PLAN.md) §4-3 に**未確定案**として並べてある。採用は都度決める。

---

## CJK グリフの制作フロー

CJK の作字原本は「作字仕様の変更」に記載する（`extract_ai_glyphs.AI_PATH` が既定値）。
.ai の PDF 互換データを PyMuPDF で直接読む（Illustrator・Adobe コネクタ不要。
Adobe コネクタは手動プレビュー用途に限り、ビルドには使わない）。

```
py -3.14 scripts/build_cjk.py        # macOS: venv の python（例: ../.venv/bin/python scripts/build_cjk.py）
  1. latin   本家 extract_glyphs.extract_all（OTF ＋ 別字形 VARIANT_FONTS）。本家の送り幅のまま
  2. cjk     extract_ai_glyphs.extract_all（.ai アートボード2）→ src/glyphs/char_uniXXXX_XXXX.svg
  3. font    build_font.build（本家 CFF 複製 ＋ 別字形 ＋ CJK SVG → skia-pathops、GSUB ss01）→ dist/fonts/*.otf → verify
  4. decal   本家 generate_decal.render を CJK グリフだけに適用（5 スキーム、幅可変＋正方形）。原本から消えた字の PNG は削除
  5. weekday 日〜土 7 字を曜日配色（docs/WEEKDAY_COLORING_PLAN.md、build_cjk.WEEKDAY）で描画
  6. previews docs/previews/hero.png, glyphset.png（README 冒頭のサムネイル）
```

- `--no-decal` は SVG と OTF まで、`--no-font` は OTF を飛ばす。OTF だけなら
  `py -3.14 scripts/build_font.py`（libcairo 不要、約 5 秒）。

- **実行環境**: Python 3.11+。Windows では `py -3.14`（PATH の `python` は依存が入っていない）。
  依存は `py -3.14 -m pip install -r requirements.txt`（本家の requirements を `-r` で取り込み＋ PyMuPDF）。
  本家 decal が使う **libcairo の DLL は pip では入らない**ので、手元の DLL ディレクトリを
  環境変数で渡す: `$env:CAIRO_DLL_DIR = "C:\Program Files\KiCad\10.0\bin"`（KiCad 同梱の
  `cairo-2.dll` を流用。GTK ランタイム等でも可）。
- **実行環境（macOS）**: Python 3.14 の venv（例: ImageAssets 直下の共有 `../.venv`）へ
  `pip install -r requirements.txt`。libcairo は `brew install cairo` で入れる。Homebrew の
  `/opt/homebrew/lib` は dyld の既定の探索先に無いため `DYLD_FALLBACK_LIBRARY_PATH=/opt/homebrew/lib`
  を渡す（共有 venv では `site-packages/sitecustomize.py` が起動時に自動設定）。
  コマンド例の `py -3.14` は venv の `python` に読み替える。
- 本家スクリプトは `sys.path` 経由で import する。**`.EN-original/` は変更しない**。
  本家 `generate_decal` の出力先はモジュール定数固定なので、`build_cjk.decal` が
  render / `_save_all_sizes` / `frame_box` を直接呼んで CJK 側の `dist/` へ書く。
- 描画一致統合（`dedupe_renders`）は CJK では行わない（同形グリフが無い）。
- 欧文の decal PNG は本家にあるため CJK 側では生成しない（SVG は OTF 検証のために持つ）。
  別字形 3 点も同じ（絵文字 PNG は本家の `n0n` `sup0n` `sub0n`）。
- トークン定義・aiscript・Misskey zip は未着手（Misskey 登録段階で本家 `glyph_tokens` 方式に倣う）。
- フェーズ2（等幅 OTF）は 2026-09-12 に完了し、v0.3.0（2026-12-06）でプロポーショナルへ移行した。
  次はフェーズ3（Misskey zip・aiscript 対応表、収録字の拡充）。

### アートボードの配置規則（`extract_ai_glyphs.GRID` が SSOT）

| ブロック | 原点(mm, 左上のインク左端) | ピッチ（横×縦 mm） | 行文字列 |
| --- | --- | --- | --- |
| ひらがな | (5.35, 37.04) | 10×15 | `あいうえおかきくけこさしすせそ` / `たちつてとなにぬねのはひふへほ` / `まみむめもらりるれろわをん` |
| カタカナ | (5.35, 97.04) | 10×15 | 同上のカタカナ |
| 半角カタカナ | (244.34, 97.04) | 10×15 | 同上（U+FF71〜） |
| 漢字 | (5.35, 177.04) | 10×15 | `日月火水木金土` / `全年` |

- v4.0.2 で全角の横ピッチが 15mm から 10mm に詰まった（送り幅は原本の位置ではなくインク幅から決める）。
- 各パスは左上座標から `floor((座標 − 原点 + 1.5mm) / ピッチ)` でセルへ割り当てる
  （手置きのズレ ±1mm を吸収、インク幅 ≤ 9mm が前提）。行文字列のインデックスが列。
- 字を足すときは **行文字列を伸ばすか行を追加**する。や行・小書き・濁点は追加時にブロック調整。
  足せるのは「収録スコープ」の 7 カテゴリに分類できる字だけ（表外の字は import 時に落ちる）。
- 行文字列に無い列にパスがあると WARN、グリッド外のパスは無視して件数を報告する。
- 旧経路（Fusion `.f3d` → `extract_dice_dxf.py` → DXF）は代替として温存し、ビルドには乗せない。

### 命名規則（本家準拠＋CJK 拡張）

かな・カタカナ・漢字は AGL 名を持たないため、本家のフォールバック規則 `uniXXXX` を用いる
（`extract_ai_glyphs.py` が生成。欧文は本家と同じ AGL 名ステム、別字形も本家と同じ
`char_{AGL}_{バリアント名}_{CP}`。例 `char_zero_numeral_0030`）:

| 文字 | コードポイント | ステム |
| --- | --- | --- |
| う | U+3046 | `char_uni3046_3046` |
| お | U+304A | `char_uni304A_304A` |
| こ | U+3053 | `char_uni3053_3053` |
| ち | U+3061 | `char_uni3061_3061` |
| ま | U+307E | `char_uni307E_307E` |
| ん | U+3093 | `char_uni3093_3093` |
| ｱ | U+FF71 | `char_uniFF71_FF71` |
| 日 | U+65E5 | `char_uni65E5_65E5` |

---

## 絶対に行わないこと

- `.EN-original/`（サブモジュール）内ファイルの変更・削除
- `_original-fonts/` 内ファイルの変更・削除
- `src/glyphs/` `dist/` への直接ファイル配置（`scripts/build_cjk.py` / `build_font.py` 経由のみ）
- CJK の送り幅規則（`metrics.SIDE_BEARING`）・win 帯・`GRID` の原点／ピッチを断りなく変えること（登録済み絵文字の再アップロードを招く）
- 凍結した等幅 OTF（`PenchantManufactureCJKMono-Regular.otf`）の上書き・削除
- フォント名（family / PS 名）・`unitsPerEm`・縦メトリクス・`ss01` の意味（数字 0 の numeral 形）を断りなく変えること
  （インストール済みフォントの差し替えや、利用側の feature 設定の修正を招く）
- 「収録スコープ」の 7 カテゴリ外の字を `GRID` の行文字列へ足すこと
  （足したい字があるときは、まず 7 カテゴリの字種表を断って更新する）
- リポジトリ名の変更に合わせてローカルの作業フォルダ名や製品名を改称すること
- 第三者フォント・商用グリフのグリフパス流用
- ライセンス表記（CC BY 4.0 / 著作者名）の削除・改ざん
- 本家（CC BY 4.0）と異なるライセンスを CJK 拡張部分へ付与すること
  （2026-09-08 に一律 CC BY 4.0 へ統一済み。区分を再導入しない）

---

## コミットメッセージ規約

本家と同一: `<type>(<scope>): <subject>`（type: `feat` `fix` `build` `docs` `chore` `style`）。
scope に `sketches` `fusion` を追加で用いてよい。
