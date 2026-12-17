import re
import shutil
import tempfile
import uuid
from pathlib import Path
from urllib.parse import urlparse

import yt_dlp
from fastapi import HTTPException
from fastapi.responses import FileResponse, JSONResponse
from starlette.background import BackgroundTask

DOWNLOAD_DIR = Path(tempfile.gettempdir()) / "videodownapp"
DOWNLOAD_DIR.mkdir(parents=True, exist_ok=True)

FACEBOOK_HOSTS = {"facebook.com", "www.facebook.com", "m.facebook.com", "fb.watch"}
YOUTUBE_HOSTS = {"youtube.com", "www.youtube.com", "m.youtube.com", "youtu.be"}


def unique_path(directory: Path, name: str) -> Path:
    suffix = Path(name).suffix[:10]
    stem = Path(name).stem
    stem = re.sub(r'[<>:"/\\|?*\x00-\x1f\x7f]', "_", stem)
    stem = re.sub(r"\s+", " ", stem).strip(" .")[:100].strip(" .") or "video"
    if stem.upper() in {"CON", "PRN", "AUX", "NUL"} or re.fullmatch(r"(COM|LPT)\d", stem.upper()):
        stem = f"_{stem}"
    safe = f"{stem}{suffix}"
    candidate = directory / safe
    n = 1
    while candidate.exists():
        candidate = directory / f"{stem} ({n}){suffix}"
        n += 1
    return candidate


def download_video(
    url: str, allowed_hosts: set[str], site_name: str, save_dir: str | None = None
):
    host = urlparse(url).hostname or ""
    if host not in allowed_hosts:
        raise HTTPException(status_code=400, detail=f"URL must be a {site_name} link")

    output_template = str(DOWNLOAD_DIR / f"{uuid.uuid4()}.%(ext)s")
    ydl_opts = {
        "outtmpl": output_template,
        "format": "mp4/best",
        "quiet": True,
        "noplaylist": True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            info = ydl.extract_info(url, download=True)
            file_path = Path(ydl.prepare_filename(info))
    except yt_dlp.utils.DownloadError as exc:
        raise HTTPException(status_code=422, detail=f"Failed to download video: {exc}") from exc

    if not file_path.exists():
        raise HTTPException(status_code=500, detail="Download completed but file was not found")

    filename = f"{info.get('title', 'video')}{file_path.suffix}"

    if save_dir:
        target_dir = Path(save_dir)
        try:
            target_dir.mkdir(parents=True, exist_ok=True)
            target = unique_path(target_dir, filename)
            shutil.move(str(file_path), target)
        except OSError as exc:
            raise HTTPException(status_code=500, detail=f"Could not save to folder: {exc}") from exc
        return JSONResponse({"saved_path": str(target)})

    return FileResponse(
        path=file_path,
        filename=filename,
        media_type="video/mp4",
        background=BackgroundTask(file_path.unlink, missing_ok=True),
    )
