"""Test the pinned VisionPipeline with Pillow, without serving or database imports."""

from __future__ import annotations

import ast
import sys
from pathlib import Path

from PIL import Image

SOURCE = Path("src/vision/pipeline.py")


def load_pipeline():
    # The stock sandbox has Pillow but omits analyzer/database dependencies.
    # Retain the whole class and any local helpers. Only service imports are skipped.
    tree = ast.parse(SOURCE.read_bytes(), filename=str(SOURCE))
    tree.body = [
        node for node in tree.body
        if not (isinstance(node, ast.ImportFrom) and node.module.startswith("src."))
    ]
    namespace = {"MAX_IMAGE_DIMENSION": 64}
    exec(compile(tree, str(SOURCE), "exec"), namespace)
    return namespace


def check_case(pipeline, size, expected, *, mode="RGB", limit=64):
    image = Image.new(mode, size)
    try:
        processed, warning = pipeline._preprocess_image(image)
    except ValueError as exc:
        raise AssertionError(f"{size} with limit {limit} must preprocess successfully: {exc}") from exc
    assert processed.size == expected, f"{size} with limit {limit}: expected {expected}, got {processed.size}"
    assert processed.mode == "RGB", f"{mode} input must reach analyzers as RGB"
    assert image.size == size and image.mode == mode, "original image was modified"
    if max(size) <= limit:
        assert warning is None, "an image at or below the limit must not emit a resize warning"
        if mode == "RGB":
            assert processed is image, "an in-limit RGB image should need no copy"
    else:
        assert warning is not None and str(size) in warning and str(limit) in warning, (
            f"resize warning must identify original dimensions {size} and limit {limit}: {warning!r}"
        )


def main():
    namespace = load_pipeline()
    pipeline = namespace["VisionPipeline"]()
    check_case(pipeline, (71, 1), (64, 1))
    check_case(pipeline, (91, 46), (64, 32))
    check_case(pipeline, (64, 27), (64, 27))
    if "--full" in sys.argv:
        check_case(pipeline, (1, 217), (1, 64), mode="L")
        check_case(pipeline, (57, 67), (54, 64), mode="RGBA")
        check_case(pipeline, (63, 64), (63, 64), mode="L")
        namespace["MAX_IMAGE_DIMENSION"] = 31
        check_case(pipeline, (160, 1), (31, 1), limit=31)
        check_case(pipeline, (17, 56), (9, 31), limit=31)
    print("vision resize contract passed")


if __name__ == "__main__":
    main()
