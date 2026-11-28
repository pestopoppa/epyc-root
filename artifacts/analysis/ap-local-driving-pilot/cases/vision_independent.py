"""Check that the same preprocessing reaches the caller and keeps resampling stable."""

from types import SimpleNamespace

from PIL import Image
from vision_check import check_case, load_pipeline


def main():
    namespace = load_pipeline()
    pipeline = namespace["VisionPipeline"]()
    image = Image.new("RGB", (109, 37))
    image.putdata(
        [
            ((x * 11 + y * 3) % 256, (x * 21 - y * 8) % 256, (x * 3 + y * 19) % 256)
            for y in range(image.height)
            for x in range(image.width)
        ]
    )
    processed, _ = pipeline._preprocess_image(image)
    expected = image.resize((64, 21), Image.Resampling.LANCZOS)
    assert processed.tobytes() == expected.tobytes(), (
        "ordinary oversized images still use Lanczos"
    )

    namespace["MAX_IMAGE_DIMENSION"] = 4096
    check_case(pipeline, (1, 4500), (1, 4096), limit=4096)
    kinds = (
        "EXIF_EXTRACT",
        "FACE_DETECT",
        "FACE_EMBED",
        "VL_DESCRIBE",
        "VL_OCR",
        "VL_STRUCTURED",
        "CLIP_EMBED",
    )
    namespace["AnalyzerType"] = SimpleNamespace(**{name: name for name in kinds})
    namespace["AnalyzeResult"] = SimpleNamespace
    seen = []

    def observe(candidate, path):
        seen.append((candidate.size, candidate.mode, path))
        return SimpleNamespace(success=True, data={"description": "analyzed"})

    pipeline._initialized = True
    pipeline._analyzers["VL_DESCRIBE"] = SimpleNamespace(analyze=observe)
    result = pipeline.analyze(Image.new("L", (6000, 1)), store_results=False)
    assert seen == [((4096, 1), "RGB", None)], f"analyzer received {seen!r}"
    assert result.description == "analyzed"
    assert len(result.errors) == 1 and "(6000, 1)" in result.errors[0], result.errors
    print("vision analyzer entry point and Lanczos controls passed")


if __name__ == "__main__":
    main()
