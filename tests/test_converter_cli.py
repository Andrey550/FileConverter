import sys
import subprocess
import wave
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

import pytest
from PIL import Image

import converter_cli
from converter_cli import ConversionError


def _ensure_or_skip(name: str) -> str:
    try:
        return converter_cli.ensure_binary(name)
    except ConversionError:
        pytest.skip(f"Требуется бинарник {name}")


def test_resolve_output_path_default(tmp_path: Path) -> None:
    src = tmp_path / "sample.png"
    src.touch()
    out = converter_cli.resolve_output_path(src, None, "jpg")
    assert out.name == "sample.jpg"


def test_convert_image_png_to_jpeg(tmp_path: Path) -> None:
    src = tmp_path / "img.png"
    dst = tmp_path / "img.jpg"

    Image.new("RGBA", (4, 4), (255, 0, 0, 255)).save(src, format="PNG")
    converter_cli.convert_image(src, dst, "jpg")

    assert dst.exists()
    with Image.open(dst) as img:
        assert img.format == "JPEG"


def test_convert_image_svg_to_png_if_imagemagick(tmp_path: Path) -> None:
    try:
        converter_cli.ensure_binary("magick")
    except ConversionError:
        try:
            converter_cli.ensure_binary("convert")
        except ConversionError:
            pytest.skip("Требуется ImageMagick (magick/convert)")

    src = tmp_path / "logo.svg"
    dst = tmp_path / "logo.png"
    src.write_text('<svg xmlns="http://www.w3.org/2000/svg" width="10" height="10"><rect width="10" height="10" fill="red"/></svg>', encoding="utf-8")

    try:
        converter_cli.convert_image(src, dst, "png")
    except ConversionError:
        pytest.skip("ImageMagick convert/magick недоступен или системный convert (Windows)")

    assert dst.exists()
    with Image.open(dst) as img:
        assert img.format == "PNG"


def test_main_overwrite_image(tmp_path: Path, monkeypatch: pytest.MonkeyPatch, capsys: pytest.CaptureFixture[str]) -> None:
    src = tmp_path / "photo.png"
    Image.new("RGB", (3, 3), (0, 255, 0)).save(src, format="PNG")

    monkeypatch.setattr(sys, "argv", ["converter_cli.py", str(src), "--format", "webp", "--overwrite"])

    converter_cli.main()

    assert not src.exists()
    output = tmp_path / "photo.webp"
    assert output.exists()

    captured = capsys.readouterr().out
    assert "Готово" in captured


def test_convert_audio_wav_to_mp3_ffmpeg(tmp_path: Path) -> None:
    ffmpeg_path = _ensure_or_skip("ffmpeg")
    src = tmp_path / "tone.wav"
    dst = tmp_path / "tone.mp3"

    # создаём 1 секунду тишины
    with wave.open(str(src), "wb") as wf:
        wf.setnchannels(1)
        wf.setsampwidth(2)
        wf.setframerate(8000)
        wf.writeframes(b"\x00\x00" * 8000)

    converter_cli.convert_audio(src, dst)

    assert dst.exists()


def test_convert_video_mp4_to_webm_ffmpeg(tmp_path: Path) -> None:
    ffmpeg_path = _ensure_or_skip("ffmpeg")
    src = tmp_path / "clip.mp4"
    dst = tmp_path / "clip.webm"

    cmd = [
        ffmpeg_path,
        "-y",
        "-f",
        "lavfi",
        "-i",
        "color=c=blue:s=16x16:d=1",
        str(src),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        pytest.skip("Не удалось создать тестовое видео ffmpeg")

    converter_cli.convert_video(src, dst)

    assert dst.exists()


def test_convert_ebook_txt_to_epub_if_ebook_convert(tmp_path: Path) -> None:
    try:
        ebook_bin = converter_cli.ensure_binary("ebook-convert")
    except ConversionError:
        pytest.skip("Требуется ebook-convert (Calibre)")

    src = tmp_path / "note.txt"
    dst = tmp_path / "note.epub"
    src.write_text("Hello ebook", encoding="utf-8")

    converter_cli.convert_ebook(src, dst)

    assert dst.exists()
