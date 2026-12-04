"""feat-031 M1 S1 の 1 章分の実測値を計測して標準出力に JSON 1 行で出す（読み取りのみ）。"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from pathlib import Path


def st(text: str) -> list[str]:
    return [
        ln for ln in text.split("\n") if not ln.startswith("> ") and ln.strip() != ""
    ]


def main(argv: list[str] | None = None) -> int:
    p = argparse.ArgumentParser()
    p.add_argument("--after-md", type=Path, required=True)
    p.add_argument("--expected-md", type=Path, required=True)
    p.add_argument("--before-md", type=Path, required=True)
    p.add_argument("--norm-md", type=Path, required=True)
    p.add_argument("--content-list", type=Path, required=True)
    p.add_argument("--images-dir", type=Path, required=True)
    args = p.parse_args(argv)

    try:
        after = args.after_md.read_bytes().decode("utf-8")
        expected = args.expected_md.read_bytes().decode("utf-8")
        before = args.before_md.read_bytes().decode("utf-8")
        norm = args.norm_md.read_bytes().decode("utf-8")
        cl_bytes = args.content_list.read_bytes()
        files = sorted(
            (f for f in args.images_dir.iterdir() if f.is_file()),
            key=lambda f: f.name,
        )
        lines = [f"{f.name} {hashlib.sha256(f.read_bytes()).hexdigest()}" for f in files]
    except (OSError, UnicodeDecodeError) as exc:
        print(f"failed to read: {exc}", file=sys.stderr)
        return 1

    result = {
        "L_after": len(after),
        "R_after": after.count("\n"),
        "mismatch_E": 0 if after == expected else 1,
        "mismatch_st": 0 if st(after) == st(before) else 1,
        "Q_after": sum(1 for ln in after.split("\n") if ln.startswith("> ")),
        "norm_same": 1 if after == norm else 0,
        "sha_cl": hashlib.sha256(cl_bytes).hexdigest(),
        "sha_img": hashlib.sha256("\n".join(lines).encode("utf-8")).hexdigest(),
        "n_img": len(files),
    }
    print(json.dumps(result, ensure_ascii=False, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    sys.exit(main())
