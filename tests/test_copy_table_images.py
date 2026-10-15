import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent / "scripts"))
import copy_table_images  # noqa: E402


def _table(*srcs: str) -> dict:
    body = "<table><tr>" + "".join(
        f'<td><img src="images/{s}"></td>' for s in srcs
    ) + "</tr></table>"
    return {"type": "table", "page_idx": 0, "table_body": body}


def _setup(tmp_path: Path, blocks: list, names: list[str]):
    cl = tmp_path / "cl.json"
    cl.write_text(json.dumps(blocks), encoding="utf-8")
    src = tmp_path / "raw"
    src.mkdir()
    for n in names:
        (src / n).write_bytes(b"\xff\xd8cell-" + n.encode())
    out = tmp_path / "out"
    return cl, src, out


def _run(cl: Path, src: Path, out: Path, *extra: str) -> int:
    return copy_table_images.main([str(cl), str(src), "-o", str(out), *extra])


def _sha(p: Path) -> str:
    return hashlib.sha256(p.read_bytes()).hexdigest()


def test_two_images_in_one_table(tmp_path: Path, capsys) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg", "b.jpg")], ["a.jpg", "b.jpg"])
    assert _run(cl, src, out) == 0
    assert sorted(p.name for p in out.iterdir()) == ["a.jpg", "b.jpg"]
    assert capsys.readouterr().out.strip() == f"refs=2 unique=2 copied=2 outdir={out}"


def test_images_in_two_tables(tmp_path: Path) -> None:
    cl, src, out = _setup(
        tmp_path, [_table("a.jpg"), _table("b.jpg")], ["a.jpg", "b.jpg"]
    )
    assert _run(cl, src, out) == 0
    assert sorted(p.name for p in out.iterdir()) == ["a.jpg", "b.jpg"]


def test_copied_bytes_identical(tmp_path: Path) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg", "b.jpg")], ["a.jpg", "b.jpg"])
    assert _run(cl, src, out) == 0
    for n in ("a.jpg", "b.jpg"):
        assert (out / n).read_bytes() == (src / n).read_bytes()


def test_figure_image_same_name_not_copied(tmp_path: Path, capsys) -> None:
    blocks = [
        {"type": "image", "page_idx": 0, "img_path": "images/a.jpg"},
        _table("a.jpg", "b.jpg"),
    ]
    cl, src, out = _setup(tmp_path, blocks, ["a.jpg", "b.jpg"])
    out.mkdir()
    (out / "a.jpg").write_bytes(b"color-figure")
    assert _run(cl, src, out) == 0
    assert (out / "a.jpg").read_bytes() == b"color-figure"
    assert (out / "b.jpg").is_file()
    assert capsys.readouterr().out.strip() == f"refs=2 unique=2 copied=1 outdir={out}"


def test_duplicate_src_copied_once(tmp_path: Path, capsys) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg", "a.jpg")], ["a.jpg"])
    assert _run(cl, src, out) == 0
    assert capsys.readouterr().out.strip() == f"refs=2 unique=1 copied=1 outdir={out}"


def test_inputs_unchanged(tmp_path: Path) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg", "b.jpg")], ["a.jpg", "b.jpg"])
    before = {p: _sha(p) for p in [cl, src / "a.jpg", src / "b.jpg"]}
    assert _run(cl, src, out) == 0
    after = {p: _sha(p) for p in before}
    assert before == after


def test_no_table_blocks_no_src_dir(tmp_path: Path, capsys) -> None:
    cl = tmp_path / "cl.json"
    cl.write_text(
        json.dumps([{"type": "text", "page_idx": 0, "text": "x"}]), encoding="utf-8"
    )
    out = tmp_path / "out"
    assert _run(cl, tmp_path / "missing", out) == 0
    assert capsys.readouterr().out.strip() == f"refs=0 unique=0 copied=0 outdir={out}"


def test_non_table_img_not_extracted(tmp_path: Path, capsys) -> None:
    blocks = [{"type": "text", "page_idx": 0, "text": '<img src="images/a.jpg">'}]
    cl = tmp_path / "cl.json"
    cl.write_text(json.dumps(blocks), encoding="utf-8")
    out = tmp_path / "out"
    assert _run(cl, tmp_path / "missing", out) == 0
    assert "refs=0" in capsys.readouterr().out


def test_empty_src_discarded(tmp_path: Path, capsys) -> None:
    blocks = [{"type": "table", "page_idx": 0, "table_body": '<td><img src=""></td>'}]
    cl = tmp_path / "cl.json"
    cl.write_text(json.dumps(blocks), encoding="utf-8")
    out = tmp_path / "out"
    assert _run(cl, tmp_path / "missing", out) == 0
    assert "refs=0" in capsys.readouterr().out


def test_content_list_missing(tmp_path: Path, capsys) -> None:
    out = tmp_path / "out"
    assert _run(tmp_path / "none.json", tmp_path, out) == 1
    assert "content list not found" in capsys.readouterr().err
    assert not out.exists()


def test_content_list_invalid_json(tmp_path: Path) -> None:
    cl = tmp_path / "cl.json"
    cl.write_text("{not json", encoding="utf-8")
    out = tmp_path / "out"
    assert _run(cl, tmp_path, out) == 1
    assert not out.exists()


def test_content_list_top_level_object(tmp_path: Path) -> None:
    cl = tmp_path / "cl.json"
    cl.write_text("{}", encoding="utf-8")
    out = tmp_path / "out"
    assert _run(cl, tmp_path, out) == 1
    assert not out.exists()


def test_content_list_invalid_utf8(tmp_path: Path, capsys) -> None:
    cl = tmp_path / "cl.json"
    cl.write_bytes(b"\xff\xfe[")
    out = tmp_path / "out"
    assert _run(cl, tmp_path, out) == 1
    assert "content list unreadable" in capsys.readouterr().err
    assert not out.exists()


def test_src_dir_missing(tmp_path: Path, capsys) -> None:
    cl = tmp_path / "cl.json"
    cl.write_text(json.dumps([_table("a.jpg")]), encoding="utf-8")
    out = tmp_path / "out"
    assert _run(cl, tmp_path / "missing", out) == 1
    assert "source images dir not found" in capsys.readouterr().err
    assert not out.exists()


def test_one_source_image_missing(tmp_path: Path, capsys) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg", "b.jpg")], ["a.jpg"])
    assert _run(cl, src, out) == 1
    assert "source image not found" in capsys.readouterr().err
    assert not (out / "a.jpg").exists()


def test_output_exists_without_overwrite(tmp_path: Path, capsys) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg")], ["a.jpg"])
    out.mkdir()
    (out / "a.jpg").write_bytes(b"old")
    assert _run(cl, src, out) == 1
    assert "output exists" in capsys.readouterr().err
    assert (out / "a.jpg").read_bytes() == b"old"


def test_output_exists_with_overwrite(tmp_path: Path) -> None:
    cl, src, out = _setup(tmp_path, [_table("a.jpg")], ["a.jpg"])
    out.mkdir()
    (out / "a.jpg").write_bytes(b"old")
    assert _run(cl, src, out, "--overwrite") == 0
    assert (out / "a.jpg").read_bytes() == (src / "a.jpg").read_bytes()
