import shutil
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import converter_cli
from converter_cli import ConversionError


TEST_RES = ROOT / "testRes"


def _ensure_or_skip(name: str) -> str:
    try:
        return converter_cli.ensure_binary(name)
    except ConversionError:
        pytest.skip(f"Требуется бинарник {name}")


@pytest.mark.skipif(not TEST_RES.exists(), reason="Папка testRes отсутствует")
def test_convert_image_from_testRes(tmp_path: Path) -> None:
    src_orig = TEST_RES / "testImage.png"
    if not src_orig.exists():
        pytest.skip("Нет testImage.png в testRes")

    src = tmp_path / src_orig.name
    shutil.copy(src_orig, src)

    dst = tmp_path / "out.webp"
    converter_cli.convert_image(src, dst, "webp")

    assert dst.exists()


@pytest.mark.skipif(not TEST_RES.exists(), reason="Папка testRes отсутствует")
def test_convert_audio_from_testRes(tmp_path: Path) -> None:
    _ensure_or_skip("ffmpeg")
    src_orig = TEST_RES / "testAudio.mp3"
    if not src_orig.exists():
        pytest.skip("Нет testAudio.mp3 в testRes")

    src = tmp_path / src_orig.name
    shutil.copy(src_orig, src)

    dst = tmp_path / "out.wav"
    converter_cli.convert_audio(src, dst)

    assert dst.exists()


@pytest.mark.skipif(not TEST_RES.exists(), reason="Папка testRes отсутствует")
def test_convert_video_from_testRes(tmp_path: Path) -> None:
    _ensure_or_skip("ffmpeg")
    src_orig = TEST_RES / "testVideo.mp4"
    if not src_orig.exists():
        pytest.skip("Нет testVideo.mp4 в testRes")

    src = tmp_path / src_orig.name
    shutil.copy(src_orig, src)

    dst = tmp_path / "out.webm"
    converter_cli.convert_video(src, dst)

    assert dst.exists()


@pytest.mark.skipif(not TEST_RES.exists(), reason="Папка testRes отсутствует")
def test_convert_book_from_testRes(tmp_path: Path) -> None:
    try:
        converter_cli.ensure_binary("ebook-convert")
    except ConversionError:
        pytest.skip("Требуется ebook-convert (Calibre)")

    src_orig = TEST_RES / "testBook.epub"
    if not src_orig.exists():
        pytest.skip("Нет testBook.epub в testRes")

    src = tmp_path / src_orig.name
    shutil.copy(src_orig, src)

    dst = tmp_path / "out.pdf"
    converter_cli.convert_ebook(src, dst)

    assert dst.exists()
