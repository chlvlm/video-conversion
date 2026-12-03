#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pymupdf>=1.24.3,<2"]
# ///
"""将 PDF 逐页导出为 PNG。用法：./pdf-to-png.py pdf/*.pdf"""

import argparse
import sys
from pathlib import Path
from tempfile import TemporaryDirectory

import pymupdf


def convert(source: Path, dpi: int) -> None:
    with pymupdf.open(source) as document:
        if not document.is_pdf:
            raise ValueError("输入文件不是 PDF")
        if document.needs_pass:
            raise ValueError("请先解锁 PDF")
        if not document.page_count:
            raise ValueError("PDF 没有页面")

        with TemporaryDirectory(dir=source.parent) as staging:
            staged = Path(staging) / "page.png"
            for number, page in enumerate(document, start=1):
                suffix = ".png" if document.page_count == 1 else f"-page-{number:03}.png"
                target = source.with_name(source.stem + suffix)
                if target.is_symlink() or (target.exists() and target.samefile(source)):
                    raise ValueError(f"无法安全写入 {target}")
                page.get_pixmap(dpi=dpi, alpha=False).save(staged)
                staged.replace(target)
                print(target)


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("pdf", type=Path, nargs="+", help="一个或多个 PDF 文件")
    parser.add_argument("--dpi", type=int, default=150, help="输出分辨率（默认 150 DPI）")
    args = parser.parse_args()
    if args.dpi < 1:
        parser.error("--dpi 必须为正整数")

    failed = False
    for source in args.pdf:
        try:
            convert(source, args.dpi)
        except (OSError, RuntimeError, ValueError, OverflowError) as error:
            print(f"{source} 转换失败：{error}", file=sys.stderr)
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
