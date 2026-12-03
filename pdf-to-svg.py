#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pymupdf>=1.24.3,<2"]
# ///
"""将 PDF 逐页导出为 SVG。用法：uv run pdf-to-svg.py pdf/*.pdf"""

import argparse
import sys
from pathlib import Path
from tempfile import NamedTemporaryFile

import pymupdf


def convert(source: Path) -> None:
    with pymupdf.open(source) as document:
        if not document.is_pdf:
            raise ValueError("输入文件不是 PDF")
        if document.needs_pass:
            raise ValueError("请先解锁 PDF")
        if not document.page_count:
            raise ValueError("PDF 没有页面")

        for number, page in enumerate(document, start=1):
            suffix = ".svg" if document.page_count == 1 else f"-page-{number:03}.svg"
            target = source.with_name(source.stem + suffix)
            if target == source or target.is_symlink():
                raise ValueError(f"无法安全写入 {target}")
            svg = page.get_svg_image(text_as_path=True)
            with NamedTemporaryFile(dir=target.parent, delete=False) as temporary:
                staged = Path(temporary.name)
            try:
                staged.write_text(svg, encoding="utf-8")
                staged.replace(target)
            finally:
                staged.unlink(missing_ok=True)
            print(target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, nargs="+", help="一个或多个 PDF 文件")
    failed = False
    for source in parser.parse_args().pdf:
        try:
            convert(source)
        except (OSError, RuntimeError, ValueError) as error:
            print(f"{source} 转换失败：{error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
