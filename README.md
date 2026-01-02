# Конвертер (CLI, Python)

Форматы:  
- Изображения: JPEG/JPG, PNG, GIF, WebP, BMP, TIFF/TIF, SVG  
- Аудио: MP3, AAC, FLAC, WAV, OGG, Opus, M4A  
- Видео: MP4, MKV, MOV, AVI, WebM  
- Книги: EPUB, PDF, MOBI, AZW3, FB2, FB2.zip, DJVU/DJV

## Установка

### Windows

1. Установите Python 3.10+ (если нет): https://www.python.org/downloads/
2. Скачайте репозиторий и перейдите в папку проекта.
3. Создайте и активируйте venv:
   ```powershell
   python -m venv .venv
   .venv\Scripts\activate
   ```
4. Установите зависимости:
   ```powershell
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Установите внешние бинарники:
   - **ffmpeg**: скачайте с https://github.com/BtbN/FFmpeg-Builds/releases, распакуйте и добавьте `bin/ffmpeg.exe` в PATH или положите в папку проекта `ffmpeg/`.
   - **ImageMagick**: установите с https://imagemagick.org/script/download.php, при установке отметьте “Add application directory to your system path”.
   - **ebook-convert**: установите Calibre с https://calibre-ebook.com/download, `ebook-convert.exe` будет в PATH или положите в `calibre/`.

### Linux (Debian/Ubuntu)

1. Установите Python 3.10+ и venv (если нет):
   ```bash
   sudo apt-get update
   sudo apt-get install -y python3 python3-venv
   ```
2. Скачайте репозиторий и перейдите в папку проекта.
3. Создайте и активируйте venv:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Установите зависимости:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Установите внешние бинарники:
   ```bash
   sudo apt-get install -y ffmpeg imagemagick calibre
   ```

### macOS

1. Установите Python 3.10+ (если нет) через Homebrew:
   ```bash
   brew install python
   ```
2. Скачайте репозиторий и перейдите в папку проекта.
3. Создайте и активируйте venv:
   ```bash
   python3 -m venv .venv
   source .venv/bin/activate
   ```
4. Установите зависимости:
   ```bash
   pip install --upgrade pip
   pip install -r requirements.txt
   ```
5. Установите внешние бинарники:
   ```bash
   brew install ffmpeg imagemagick calibre
   ```

## Использование

### Базовый синтаксис

```bash
python converter_cli.py <путь_к_файлу> --format <целевой_формат> [-o <выходной_путь>] [--overwrite]
```

- `--format` (обязательно): целевой формат (расширение без точки).
- `-o` / `--output` (опционально): путь для сохранения результата. Если не указан, используется имя исходного файла с новым расширением.
- `--overwrite` (опционально): перезаписать исходный файл. Нельзя использовать вместе с `-o`.

### Примеры

#### Изображения

```bash
# PNG → JPEG
python converter_cli.py photo.png --format jpg

# SVG → PNG (требуется ImageMagick)
python converter_cli.py logo.svg --format png

# PNG → WebP
python converter_cli.py image.png --format webp
```

#### Аудио

```bash
# WAV → MP3
python converter_cli.py track.wav --format mp3

# FLAC → AAC
python converter_cli.py album.flac --format aac

# MP3 → WAV
python converter_cli.py song.mp3 --format wav
```

#### Видео

```bash
# MKV → MP4
python converter_cli.py movie.mkv --format mp4

# MOV → WebM
python converter_cli.py clip.mov --format webm

# AVI → MKV
python converter_cli.py video.avi --format mkv
```

#### Книги

```bash
# EPUB → PDF
python converter_cli.py book.epub --format pdf

# FB2.zip → MOBI
python converter_cli.py novel.fb2.zip --format mobi

# PDF → EPUB
python converter_cli.py doc.pdf --format epub
```

#### Перезапись исходного файла

```bash
# PNG → WebP, исходный файл будет перезаписан
python converter_cli.py photo.png --format webp --overwrite
```

#### Указание выходного пути

```bash
# Сохранить в конкретную папку
python converter_cli.py input.mp4 --format avi -o C:\output\video.avi
```

## Тесты

```bash
pytest
```

Тесты покрывают конвертацию изображений, аудио, видео и книг. Для тестов с внешними бинарниками (ffmpeg, ebook-convert, ImageMagick) требуется их наличие в PATH или в подпапках проекта (`ffmpeg/`, `imagemagick/`, `calibre/`); при отсутствии тесты пропускаются.

Интеграционные тесты используют файлы из папки `testRes/`. Если хотите исключить их из репозитория, добавьте `testRes/` в `.gitignore`.
