"""feat-027 M1 S1 の実測値を計測する実験コード。

サブコマンド:
  snapshot: images ディレクトリ直下のファイルの SHA-256 を JSON に保存する
  check:    S1 の出力 J1 と A/B の関係を計測して JSON を標準出力に出す
詳細は docs/issues/feat-027-table-cell-images/m1-copy-cell-images/design.md §1.10.1 を参照。
"""

from __future__ import annotations

import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

CELL_IMG_RE = re.compile(r'<img\b[^>]*?\bsrc="([^"]*)"')


def sha256_of(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def cmd_snapshot(args: argparse.Namespace) -> int:
    out: Path = args.output
    if out.exists():
        print(f"snapshot exists: {out}", file=sys.stderr)
        return 1
    files = {
        p.name: sha256_of(p)
        for p in sorted(args.images_dir.iterdir(), key=lambda p: p.name)
        if p.is_file()
    }
    out.write_text(
        json.dumps({"files": files}, ensure_ascii=False, indent=2), encoding="utf-8"
    )
    return 0


def cmd_check(args: argparse.Namespace) -> int:
    data = json.loads(args.content_list.read_text(encoding="utf-8"))
    snapshot = json.loads(args.snapshot.read_text(encoding="utf-8"))["files"]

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

    images_dir: Path = args.images_dir
    raw_dir: Path = args.raw_dir
    j1 = {p.name for p in images_dir.iterdir() if p.is_file()}

    diff_b = 0
    for x in b - a:
        p = images_dir / x
        if not p.is_file() or p.read_bytes() != (raw_dir / x).read_bytes():
            diff_b += 1

    diff_a = 0
    for x in a:
        p = images_dir / x
        if not p.is_file() or x not in snapshot or sha256_of(p) != snapshot[x]:
            diff_a += 1

    result = {
        "J1": sorted(j1),
        "J1_count": len(j1),
        "d_J1": sum(len(x) for x in j1),
        "mismatch": 0 if j1 == (a | b) else 1,
        "diff_B": diff_b,
        "diff_A": diff_a,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="feat-027 M1 S1 の計測")
    sub = parser.add_subparsers(dest="command", required=True)

    p_snap = sub.add_parser("snapshot")
    p_snap.add_argument("--images-dir", type=Path, required=True)
    p_snap.add_argument("-o", "--output", type=Path, required=True)
    p_snap.set_defaults(func=cmd_snapshot)

    p_check = sub.add_parser("check")
    p_check.add_argument("--content-list", type=Path, required=True)
    p_check.add_argument("--raw-dir", type=Path, required=True)
    p_check.add_argument("--images-dir", type=Path, required=True)
    p_check.add_argument("--snapshot", type=Path, required=True)
    p_check.set_defaults(func=cmd_check)

    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    args = parse_args(argv)
    return args.func(args)


if __name__ == "__main__":
    sys.exit(main())
