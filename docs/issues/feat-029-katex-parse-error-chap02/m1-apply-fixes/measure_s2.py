"""feat-028 M2 ステージ S2 の実測値を計測する実験コード（読み取りのみ）。"""

import argparse
import hashlib
import json
import sys
from pathlib import Path


def sha256_hex(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def read_text(path: str) -> str:
    return Path(path).read_bytes().decode("utf-8")


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--before-md", required=True)
    parser.add_argument("--after-md", required=True)
    parser.add_argument("--norm-md", required=True)
    parser.add_argument("--fixes", required=True)
    parser.add_argument("--content-list", required=True)
    parser.add_argument("--images-dir", required=True)
    args = parser.parse_args()

    try:
        before = read_text(args.before_md)
        after = read_text(args.after_md)
        norm = read_text(args.norm_md)
        fixes = json.loads(read_text(args.fixes))["fixes"]
        sha_cl = sha256_hex(Path(args.content_list).read_bytes())
        images = sorted(p for p in Path(args.images_dir).iterdir() if p.is_file())
        lines = [f"{p.name} {sha256_hex(p.read_bytes())}" for p in images]
        sha_img = sha256_hex("\n".join(lines).encode("utf-8"))
        n_img = len(images)
        expected = before
        for fix in fixes:
            expected = expected.replace(fix["old"], fix["new"], 1)
        old_counts = {fix["id"]: after.count(fix["old"]) for fix in fixes}
        new_counts = {fix["id"]: after.count(fix["new"]) for fix in fixes}
    except (OSError, UnicodeDecodeError, json.JSONDecodeError, KeyError) as e:
        print(f"failed to read: {e}", file=sys.stderr)
        return 1

    result = {
        "L_after": len(after),
        "R_after": after.count("\n"),
        "mismatch": 1 if after != expected else 0,
        "norm_same": 1 if after == norm else 0,
        "old_counts": old_counts,
        "new_counts": new_counts,
        "sha_cl": sha_cl,
        "sha_img": sha_img,
        "n_img": n_img,
    }
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
