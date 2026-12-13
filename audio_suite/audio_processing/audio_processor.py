import os, shutil, subprocess, traceback
import tempfile
from pathlib import Path

from pydub import AudioSegment
from mutagen.id3 import ID3, ID3NoHeaderError

ffmpeg_dir = r"C:\Users\Noah Richey\Development Tools"

os.environ["PATH"] = ffmpeg_dir + os.pathsep + os.environ["PATH"]
TARGET = -10.0 

def process(src: str, dst: str):
    os.makedirs(dst, exist_ok=True)

    for root, dirs, files in os.walk(src):
        for file in files:
            if not file.lower().endswith(".mp3"):
                continue
            audio = AudioSegment.from_mp3(os.path.join(root, file))
            if audio.dBFS != TARGET:
                adjusted = audio.apply_gain(TARGET - audio.dBFS)
                adjusted.export(os.path.join(dst, file), format="mp3", bitrate="320k")
                print(f"{file}: {audio.dBFS:.1f} -> {adjusted.dBFS:.1f} dBFS")
            else:
                shutil.copy2(os.path.join(root, file), dst)
                print(f"{file}: {audio.dBFS:.1f} -> {audio.dBFS:.1f} dBFS")


def process_in_place(folder: str):
    if not folder:
        raise ValueError("Folder path must not be empty.")

    folder_path = Path(folder)
    if not folder_path.exists():
        raise ValueError(f"Folder does not exist: {folder_path}")
    if not folder_path.is_dir():
        raise ValueError(f"Path is not a folder: {folder_path}")

    files = sorted(
        path for path in folder_path.rglob("*")
        if path.is_file() and path.suffix.casefold() == ".mp3"
    )
    if not files:
        raise ValueError(f"No MP3 files found in folder: {folder_path}")

    for path in files:
        audio = AudioSegment.from_mp3(str(path))
        if audio.dBFS == TARGET:
            print(f"{path.name}: {audio.dBFS:.1f} -> {audio.dBFS:.1f} dBFS")
            continue

        try:
            tags = ID3(path)
        except ID3NoHeaderError:
            tags = None

        adjusted = audio.apply_gain(TARGET - audio.dBFS)
        temp_fd, temp_name = tempfile.mkstemp(suffix=".mp3", dir=path.parent)
        os.close(temp_fd)
        try:
            adjusted.export(temp_name, format="mp3", bitrate="320k")
            if tags is not None:
                tags.save(temp_name)
            shutil.copystat(path, temp_name)
            os.replace(temp_name, path)
        finally:
            if os.path.exists(temp_name):
                os.unlink(temp_name)
        print(f"{path.name}: {audio.dBFS:.1f} -> {adjusted.dBFS:.1f} dBFS")
