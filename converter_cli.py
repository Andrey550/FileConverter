import argparse
import shutil
import subprocess
import sys
from pathlib import Path

from PIL import Image


IMAGE_FORMATS = {"jpeg", "jpg", "png", "gif", "webp", "bmp", "tiff", "tif", "svg"}
AUDIO_FORMATS = {"mp3", "aac", "flac", "wav", "ogg", "opus", "m4a"}
VIDEO_FORMATS = {"mp4", "mkv", "mov", "avi", "webm"}
EBOOK_FORMATS = {"epub", "pdf", "mobi", "azw3", "fb2", "fb2.zip", "djvu", "djv"}


class ConversionError(Exception):
    pass


def ensure_binary(name: str) -> str:
    script_dir = Path(__file__).parent
    if sys.platform == "win32":
        local_path = script_dir / f"{name}.exe"
    else:
        local_path = script_dir / name

    if local_path.exists():
        return str(local_path)

    subdirs = ["ffmpeg", "imagemagick", "calibre"]
    for subdir in subdirs:
        subdir_path = script_dir / subdir
        if subdir_path.is_dir():
            if sys.platform == "win32":
                exe_path = subdir_path / f"{name}.exe"
            else:
                exe_path = subdir_path / name
            if exe_path.exists():
                return str(exe_path)

    path = shutil.which(name)
    if not path:
        raise ConversionError(
            f"Не найден бинарник '{name}' в PATH и в папке проекта (включая подпапки ffmpeg, imagemagick, calibre). "
            f"Установите его или положите в папку проекта."
        )
    return path


def resolve_output_path(input_path: Path, output: Path | None, target_ext: str) -> Path:
    if output:
        return Path(output)
    stem = input_path.stem
    return input_path.with_name(f"{stem}.{target_ext}")


def convert_image(input_path: Path, output_path: Path, target_format: str) -> None:
    target_format_upper = "JPEG" if target_format in {"jpg", "jpeg"} else target_format.upper()

    if input_path.suffix.lower() == ".svg":
        last_error: ConversionError | None = None
        for name in ("magick", "convert"):
            try:
                binary = ensure_binary(name)
            except ConversionError as exc:
                last_error = exc
                continue

            if name == "convert" and sys.platform == "win32" and "system32" in binary.lower():
                # Это системная утилита Windows, не ImageMagick
                last_error = ConversionError(
                    "Найден системный convert (Windows). Установите ImageMagick или используйте magick.exe."
                )
                continue

            cmd = [binary, str(input_path), str(output_path)]
            result = subprocess.run(cmd, capture_output=True, text=True)
            if result.returncode == 0:
                return
            last_error = ConversionError(
                f"{name} ошибка: {result.stderr.strip()}\n"
                "Для конвертации SVG нужен ImageMagick (magick/convert)."
            )

        if last_error:
            raise last_error
        raise ConversionError("Для конвертации SVG нужен ImageMagick (magick/convert).")

    with Image.open(input_path) as img:
        if target_format_upper == "JPEG" and img.mode in ("RGBA", "LA"):
            img = img.convert("RGB")
        img.save(output_path, format=target_format_upper)


def run_ffmpeg(input_path: Path, output_path: Path) -> None:
    ffmpeg = ensure_binary("ffmpeg")
    cmd = [
        ffmpeg,
        "-y",
        "-i",
        str(input_path),
        str(output_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise ConversionError(f"ffmpeg ошибка: {result.stderr.strip()}")


def convert_audio(input_path: Path, output_path: Path) -> None:
    run_ffmpeg(input_path, output_path)


def convert_video(input_path: Path, output_path: Path) -> None:
    run_ffmpeg(input_path, output_path)


def convert_ebook(input_path: Path, output_path: Path) -> None:
    ebook_convert = ensure_binary("ebook-convert")
    cmd = [
        ebook_convert,
        str(input_path),
        str(output_path),
    ]
    result = subprocess.run(cmd, capture_output=True, text=True)
    if result.returncode != 0:
        raise ConversionError(f"ebook-convert ошибка: {result.stderr.strip()}")


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="CLI-конвертер для изображений, аудио, видео и электронных книг."
    )
    parser.add_argument("input", type=Path, help="Исходный файл")
    parser.add_argument(
        "--format",
        required=True,
        help="Целевой формат (расширение без точки)",
    )
    parser.add_argument(
        "-o",
        "--output",
        type=Path,
        help="Путь для сохранения результата. Если не указан, будет использовано имя исходного файла с новым расширением.",
    )
    parser.add_argument(
        "--overwrite",
        action="store_true",
        help="Перезаписать исходный файл (использовать с осторожностью)",
    )
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    input_path: Path = args.input
    target_format = args.format.lower().lstrip(".")
    output_path = resolve_output_path(input_path, args.output, target_format)

    if not input_path.exists():
        raise SystemExit(f"Файл не найден: {input_path}")

    def norm_ext(path: Path) -> str:
        name = path.name.lower()
        if name.endswith(".fb2.zip"):
            return "fb2.zip"
        return path.suffix.lower().lstrip(".")

    suffix = norm_ext(input_path)

    if args.overwrite:
        if args.output:
            raise SystemExit("Нельзя использовать --overwrite вместе с -o/--output")
        if suffix == target_format:
            raise SystemExit("Исходный и целевой формат совпадают, перезапись не требуется")
        temp_path = output_path.with_suffix(f".tmp.{target_format}")
        final_output = temp_path
    else:
        final_output = output_path

    try:
        if suffix in IMAGE_FORMATS and target_format in IMAGE_FORMATS:
            convert_image(input_path, final_output, target_format)
        elif suffix in AUDIO_FORMATS and target_format in AUDIO_FORMATS:
            convert_audio(input_path, final_output)
        elif suffix in VIDEO_FORMATS and target_format in VIDEO_FORMATS:
            convert_video(input_path, final_output)
        elif suffix in EBOOK_FORMATS and target_format in EBOOK_FORMATS:
            convert_ebook(input_path, final_output)
        else:
            raise ConversionError(
                "Неподдерживаемая комбинация форматов. Проверьте исходное расширение и параметр --format."
            )
    except ConversionError as exc:
        raise SystemExit(str(exc)) from exc

    if args.overwrite:
        input_path.unlink()
        final_output.rename(output_path)

    print(f"Готово: {output_path}")


if __name__ == "__main__":
    main()
