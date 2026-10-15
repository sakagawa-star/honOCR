"""表のセル内画像のコピースクリプト。

MinerU の content_list の表ブロックの table_body（HTML）に <img src="..."> として
現れる画像（セル内画像）を、MinerU の生の出力の images/ からコピー先へコピーする。
詳細は docs/issues/feat-027-table-cell-images/m1-copy-cell-images/design.md を参照。
"""

from __future__ import annotations

import argparse
import json
import re
import shutil
import sys
from pathlib import Path

CELL_IMG_RE = re.compile(r'<img\b[^>]*?\bsrc="([^"]*)"')


def extract_cell_image_names(data: list) -> list[str]:
    """全表ブロックのセル内画像の参照のベース名を出現順に返す（重複あり）。"""
    names: list[str] = []
    for block in data:
        if not isinstance(block, dict):
            continue
        if block.get("type") != "table":
            continue
        body = block.get("table_body")
        if not isinstance(body, str):
            continue
        for src in CELL_IMG_RE.findall(body):
            name = Path(src).name
            if name == "":
                continue
            names.append(name)
    return names


def figure_image_names(data: list) -> set[str]:
    """図ブロック（img_path を持つ要素）の画像のベース名の集合を返す。"""
    names: set[str] = set()
    for block in data:
        if not isinstance(block, dict):
            continue
        img_path = block.get("img_path")
        if isinstance(img_path, str):
            names.add(Path(img_path).name)
    return names


def plan_copies(data: list) -> tuple[list[str], list[str], list[str]]:
    """(refs_names, unique_names, to_copy) を返す。"""
    refs_names = extract_cell_image_names(data)
    unique_names = list(dict.fromkeys(refs_names))
    figure_names = figure_image_names(data)
    to_copy = [n for n in unique_names if n not in figure_names]
    return refs_names, unique_names, to_copy


def validate(
    to_copy: list[str], src_images_dir: Path, outdir: Path, overwrite: bool
) -> list[str]:
    """§1.4.2 の 3〜5 の検証。エラーメッセージのリストを返す（空 = 合格）。"""
    errors: list[str] = []
    if not to_copy:
        return errors

    if not src_images_dir.is_dir():
        errors.append(f"source images dir not found: {src_images_dir}")
    else:
        for name in to_copy:
            if not (src_images_dir / name).is_file():
                errors.append(f"source image not found: {src_images_dir / name}")

    if not overwrite:
        for name in to_copy:
            if (outdir / name).exists():
                errors.append(f"output exists: {outdir / name} (use --overwrite)")

    return errors


def copy_images(to_copy: list[str], src_images_dir: Path, outdir: Path) -> int:
    """to_copy の各ファイルをバイト単位でコピーし、コピー件数を返す。"""
    if not to_copy:
        return 0
    outdir.mkdir(parents=True, exist_ok=True)
    for name in to_copy:
        shutil.copyfile(src_images_dir / name, outdir / name)
    return len(to_copy)


def parse_args(argv: list[str] | None = None) -> argparse.Namespace:
    """CLI 引数の解析。"""
    parser = argparse.ArgumentParser(
        description="表のセル内画像を MinerU の生の出力からコピーする"
    )
    parser.add_argument("content_list", type=Path, help="content_list の JSON ファイル")
    parser.add_argument("src_images_dir", type=Path, help="コピー元ディレクトリ")
    parser.add_argument(
        "-o",
        "--outdir",
        type=Path,
        required=True,
        help="コピー先ディレクトリ（存在しなければ作成する）",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="コピー先の同名ファイルを上書きする",
    )
    return parser.parse_args(argv)


def main(argv: list[str] | None = None) -> int:
    """全体制御。終了コードを返す。"""
    args = parse_args(argv)
    content_list: Path = args.content_list
    src_images_dir: Path = args.src_images_dir
    outdir: Path = args.outdir

    if not content_list.is_file():
        print(f"content list not found: {content_list}", file=sys.stderr)
        return 1

    try:
        data = json.loads(content_list.read_text(encoding="utf-8"))
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        print(f"content list unreadable: {content_list} ({exc})", file=sys.stderr)
        return 1
    if not isinstance(data, list):
        print(
            f"content list unreadable: {content_list} "
            f"(content list is not an array: {content_list})",
            file=sys.stderr,
        )
        return 1

    refs_names, unique_names, to_copy = plan_copies(data)

    errors = validate(to_copy, src_images_dir, outdir, args.overwrite)
    if errors:
        for e in errors:
            print(e, file=sys.stderr)
        return 1

    try:
        copied = copy_images(to_copy, src_images_dir, outdir)
    except OSError as exc:
        print(f"copy failed: {exc}", file=sys.stderr)
        return 1

    print(
        f"refs={len(refs_names)} unique={len(unique_names)} "
        f"copied={copied} outdir={outdir}"
    )
    return 0


if __name__ == "__main__":
    sys.exit(main())
