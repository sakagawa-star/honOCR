# feat-027 M1 実験ログ（S1）

想定値の式・外れとみなす幅は `../roadmap.md` §7 S1 を参照する（本書は判定基準を書かない）。手順は `design.md` §1.10.2。

## S1: `copy_table_images.py` の実行（実行単位 1 / 1）

### 直前予測（2026-10-15、実行前）

`../roadmap.md` §7 S1 の各式に、同節の入力（ロードマップで固定した定数 P1〜P3）を代入した値。

| 項目 | 式 | 代入した値（出所） | 予測値 |
|---|---|---|---|
| `copied` | `\|B ∖ A\|` | `\|B\|` = 7、`\|A ∩ B\|` = 0（P2） | 7 |
| `refs` | 7 | `src` の出現回数 7（P2） | 7 |
| `unique` | `\|B\|` | `\|B\|` = 7（P2） | 7 |
| `\|J1\|` | `\|A\| + \|B ∖ A\|` | `\|A\|` = 12（P1・P2）、`\|B ∖ A\|` = 7（P2） | 19 |
| `d(J1)` | `d(A) + d(B ∖ A)` | `d(A)` = 816、`d(B ∖ A)` = `d(B)` = 476（P2） | 1,292 |
| `mismatch(J1, A ∪ B)` | 0 | — | 0 |
| `diff_B` | 0 | `{RAW}` ⊇ `B`（P3） | 0 |
| `diff_A` | 0 | S1 の前の `{N}/images/` = `A`（P1） | 0 |

外れとみなす幅: 0（`../roadmap.md` §7 S1）。

### 実行（2026-10-15）

- 事前スナップショット: `measure_s1.py snapshot` → 終了コード 0（`s1_snapshot.json`）
- S1: `uv run python scripts/copy_table_images.py "{N}/マスタリングTCP_IP_gray300_content_list.json" "{RAW}" -o "{N}/images"`（`--overwrite` なし）→ 終了コード 0、標準エラーなし
  - 標準出力: `refs=7 unique=7 copied=7 outdir={N}/images`
- 計測: `measure_s1.py check` → 終了コード 0

### 照合

| 項目 | 予測値 | 実測値 | 差 |
|---|---|---|---|
| `copied` | 7 | 7 | 0 |
| `refs` | 7 | 7 | 0 |
| `unique` | 7 | 7 | 0 |
| `\|J1\|` | 19 | 19 | 0 |
| `d(J1)` | 1,292 | 1,292 | 0 |
| `mismatch(J1, A ∪ B)` | 0 | 0 | 0 |
| `diff_B` | 0 | 0 | 0 |
| `diff_A` | 0 | 0 | 0 |

### S1 の出力（M2〔S2〕の入力）

`J1_count` = 19、`d_J1` = 1,292。`J1`（`{N}/images/` のファイル名、辞書順）:

```
1b593a58ac8a6990493ca83c1eded834065aaa9cc7c53be2c8727a0777492756.jpg
292187d2ba754259f59eac61be3fb3627fa5859b546ce1ef66dac3fc0034147a.jpg
33eabaa4aab229fdea4dc7bce5759bfb805a53c6c56bbb51d85f553534b388fd.jpg
48ce289ea33c5d0d4b2b7bd03585eb56f5a8698f537c3d24628ec84785568e8e.jpg
5bde0eb75bc844286aecc3a67c50a66f1fb713d91a1cc7fb08de329401ce8035.jpg
64ac715c74e86364fc5f1210337fd6c0722e97c36150b4c8b28f681274d789d3.jpg
65d4e5fc138793dc07fdaf661b25212fe9d856a68506eb20f439d9ad2c3737e3.jpg
66ebfeccada765c631308476693bf39b233328086e47aa70c9d5b5d412e6c6c8.jpg
71980d64bedeb5120fdcf134d7c15ef6260814e81c3d859ddbfbafb300585a85.jpg
7231724280832cd1727d88e366cb5761ae6afabc96d85ba8b841c73083a97c31.jpg
846341c82ac7fd087f2623383893a7a8aeb42e82ed9448c789ebddfee535455d.jpg
a97cbda0cf5c6ae011bd315a124abe387dc51b72ea8d7319040a2a3df0cbf9b6.jpg
b50740bf12bc5c3e3850ca8989457a7f11b896f974f54bd0f300767b8ed3c456.jpg
b58cb7856f3789cea7ba94d9a102ef23c5d26c025e6ccfdf8daf81ed9fc976ec.jpg
bb06725e1f8615a0b5f71c56adb96e8753529c3e92724ddfbe92d9b51fe2c5bf.jpg
c6f1d4c38ee0474a8ec8bbd9bd2ae82d37079e91e61e8b7d955d8ad523621566.jpg
cdfaa40e1548f27b4f21122211df1260c54d721944beec5d5c4e0e7f90779d95.jpg
dd8eb3a941a70b5ce4166fda67a191bb720c48adb0afe6ffaad9f7b7cf3d8326.jpg
ead60846424e3cf4f1dd52477b7e76c1467f2dfaa7955814e2bddfaae457ff06.jpg
```
