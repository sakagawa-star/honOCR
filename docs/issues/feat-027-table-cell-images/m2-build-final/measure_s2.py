"""feat-027 M2 S2 の実測値を計測する実験コード。

正規化済みディレクトリ N と final ディレクトリ F を比べ、JSON を標準出力に出す。
詳細は docs/issues/feat-027-table-cell-images/m2-build-final/design.md §1.10.1 を参照。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

CONTENT_LIST_SUFFIX = "_content_list.json"
CELL_IMG_RE = re.compile(r'<img\b[^>]*?\bsrc="([^"]*)"')
IMAGE_REF_RE = re.compile(r"images/[^\s)\"'<>]+")
J1_LINE_RE = re.compile(r"^[0-9a-f]{64}\.jpg$")


def same_bytes(a: Path, b: Path) -> bool:
    if not a.is_file() or not b.is_file():
        return False
    return a.read_bytes() == b.read_bytes()


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="feat-027 M2 S2 の計測")
    parser.add_argument("--normalized-dir", type=Path, required=True)
    parser.add_argument("--final-dir", type=Path, required=True)
    parser.add_argument("--j1-log", type=Path, required=True)
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    n_dir: Path = args.normalized_dir
    f_dir: Path = args.final_dir

    cls = sorted(n_dir.glob(f"*{CONTENT_LIST_SUFFIX}"))
    if len(cls) != 1:
        print(f"content list not unique: {n_dir}", file=sys.stderr)
        return 1
    cl_name = cls[0].name
    base = cl_name[: -len(CONTENT_LIST_SUFFIX)]
    md_name = base + ".md"

    f_images = f_dir / "images"
    i_f: set[str] = set()
    if f_images.is_dir():
        i_f = {p.name for p in f_images.iterdir() if p.is_file()}

    j1: set[str] = set()
    for line in args.j1_log.read_text(encoding="utf-8").splitlines():
        if J1_LINE_RE.match(line):
            j1.add(line)

    data = json.loads((n_dir / cl_name).read_text(encoding="utf-8"))
    a: set[str] = set()
    b: set[str] = set()
    for block in data:
        if not isinstance(block, dict):
            continue
        img_path = block.get("img_path")
        if isinstance(img_path, str):
            a.add(Path(img_path).name)
        if block.get("type") == "table" and isinstance(block.get("table_body"), str):
            for src in CELL_IMG_RE.findall(block["table_body"]):
                name = Path(src).name
                if name != "":
                    b.add(name)

    f_md = f_dir / md_name
    r: set[str] = set()
    if f_md.is_file():
        r = {
            Path(m).name
            for m in IMAGE_REF_RE.findall(f_md.read_text(encoding="utf-8"))
        }

    diff_f = 0
    for x in i_f:
        n_img = n_dir / "images" / x
        if not n_img.is_file() or not same_bytes(n_img, f_images / x):
            diff_f += 1

    result = {
        "I_f_count": len(i_f),
        "d_I_f": sum(len(x) for x in i_f),
        "mismatch_md": 0 if same_bytes(f_md, n_dir / md_name) else 1,
        "mismatch_cl": 0 if same_bytes(f_dir / cl_name, n_dir / cl_name) else 1,
        "mismatch_J1": 0 if i_f == j1 else 1,
        "mismatch_AB": 0 if i_f == (a | b) else 1,
        "R_minus_I_f": len(r - i_f),
        "diff_f": diff_f,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
