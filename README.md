# videoDownApp

A FastAPI application with a hello world endpoint and a health check endpoint.

## Setup

1. Create the virtual environment (skip if `venv/` already exists):

   ```powershell
   python -m venv venv
   ```

2. Activate it:

   ```powershell
   venv\Scripts\Activate.ps1
   ```

3. Install the dependencies:

   ```powershell
   pip install -r requirements.txt
   ```

## Project structure

```text
app/
  main.py             FastAPI app factory: mounts static files, includes routers
  routers/
    pages.py          /, /health, /ui
    downloads.py      /download/facebook, /download/youtube
  services/
    video_downloader.py   yt-dlp download logic shared by the download routes
  static/             Frontend served at /ui (index.html, style.css, app.js)
desktop.py            Desktop entry point (pywebview window + background server)
api/
  index.py            Vercel serverless entrypoint (re-exports app.main:app)
vercel.json           Vercel routing/function config
```

## Running

```powershell
venv\Scripts\python.exe -m uvicorn app.main:app --reload
```

Or, with the virtual environment activated:

```powershell
uvicorn app.main:app --reload
```

The app will be available at http://127.0.0.1:8000.

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/` | Returns a hello world message |
| GET | `/health` | Returns the app's health status |
| POST | `/download/facebook` | Downloads a public Facebook video given `{"url": "..."}` and returns the MP4 file |
| POST | `/download/youtube` | Downloads a public YouTube video given `{"url": "..."}` and returns the MP4 file |
| GET | `/ui` | Serves the browser/desktop frontend for pasting a link and downloading |

## Desktop app

The same FastAPI app can run inside a native desktop window via [pywebview](https://pywebview.flowrl.com/), with the API server running in a background thread.

### Run without packaging

```powershell
venv\Scripts\python.exe -m pip install -r requirements-desktop.txt
venv\Scripts\python.exe desktop.py
```

This opens a window loading the local UI. A free port is picked automatically each run.

### Build a standalone .exe

1. Install the build-only dependency:

   ```powershell
   venv\Scripts\python.exe -m pip install -r requirements-build.txt
   ```

2. Build:

   ```powershell
   venv\Scripts\python.exe -m PyInstaller --noconfirm --onedir --name VideoDownloader --add-data "app/static;app/static" desktop.py
   ```

3. The packaged app is at `dist\VideoDownloader\VideoDownloader.exe` — it can be copied/shared and run without Python installed on the target machine.

## Deploying to Vercel

The app deploys as a Vercel serverless Python function via `api/index.py`, which re-exports `app.main:app`. `vercel.json` routes every request to that function and sets a 60s execution timeout.

```powershell
npm install -g vercel   # one-time
vercel login            # one-time, opens a browser
vercel                  # deploy a preview
vercel --prod           # deploy to production
```

Only `requirements.txt` (fastapi, uvicorn, yt-dlp) is installed for the deployment — `pywebview` (desktop-only, in `requirements-desktop.txt`) is intentionally excluded.

**Known limitation:** Vercel serverless functions cap response payloads at roughly 4.5 MB and have an execution time limit. The hello-world, health check, and UI routes work normally, but `/download/facebook` and `/download/youtube` will only succeed for very short/small clips — larger videos will fail or time out. This is a platform constraint, not a bug; downloading larger videos should be done via the local server or the desktop app.
