# Конвертер (CLI, Python)

Форматы:  
- Изображения: JPEG/JPG, PNG, GIF, WebP, BMP, TIFF/TIF, SVG  
- Аудио: MP3, AAC, FLAC, WAV, OGG, Opus, M4A  
- Видео: MP4, MKV, MOV, AVI, WebM  
- Книги: EPUB, PDF, MOBI, AZW3, FB2, FB2.zip, DJVU/DJV

## Установка (venv)
```bash
python -m venv .venv
.venv/Scripts/activate  # Windows
source .venv/bin/activate  # Linux/macOS
pip install --upgrade pip
pip install -r requirements.txt
```

Внешние бинарники (ищутся сначала в папке проекта и подпапках ffmpeg/imagemagick/calibre, затем в PATH):  
- ffmpeg (аудио/видео) — Win: ffmpeg.exe, Linux/macOS: ffmpeg  
- ebook-convert (Calibre) — Win: ebook-convert.exe, Linux/macOS: ebook-convert  
- ImageMagick для SVG: предпочтительно `magick` (Win) или `convert` (Linux/macOS).  

Можно положить exe-файлы в папку проекта или в подпапки ffmpeg/imagemagick/calibre, чтобы не устанавливать в PATH.  

Установка на Linux (пример Debian/Ubuntu):  
```bash
sudo apt-get update
sudo apt-get install -y ffmpeg imagemagick calibre
```

## Запуск
```bash
python converter_cli.py <путь_к_файлу> --format <целевой_формат> [-o <выходной_путь>] [--overwrite]
```

Примеры:
```bash
# Изображения
python converter_cli.py photo.png --format jpg
python converter_cli.py logo.svg --format png

# Аудио
python converter_cli.py track.wav --format mp3

# Видео
python converter_cli.py movie.mkv --format mp4

# Книги
python converter_cli.py book.epub --format pdf
python converter_cli.py novel.fb2.zip --format mobi
```

Выходной путь по умолчанию: имя входного файла с новым расширением. Ошибки бинарников ffmpeg/ebook-convert выводятся в консоль.

## Тесты
```bash
pytest
```
Тесты покрывают конвертацию изображений, аудио, видео и книг. Для тестов с внешними бинарниками (ffmpeg, ebook-convert, ImageMagick) требуется их наличие в PATH или в подпапках проекта; при отсутствии тесты пропускаются.

Интеграционные тесты используют файлы из папки `testRes/`. Если хотите исключить их из репозитория, добавьте `testRes/` в `.gitignore`.
