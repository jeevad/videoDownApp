const form = document.getElementById("download-form");
const urlInput = document.getElementById("url");
const submitBtn = document.getElementById("submit-btn");
const status = document.getElementById("status");

const isDesktop = () => !!(window.pywebview && window.pywebview.api);
let saveDir = null;

async function initFolder() {
  const api = window.pywebview.api;
  saveDir = await api.get_save_dir();
  if (!saveDir) saveDir = await api.choose_save_dir(); // ask once, then remembered
  if (!saveDir) saveDir = await api.default_dir();
  showFolder();
}

function showFolder() {
  document.getElementById("folder").textContent = saveDir;
  document.getElementById("folder-row").hidden = false;
}

window.addEventListener("pywebviewready", () => {
  initFolder();
  document.getElementById("change-folder").addEventListener("click", async (e) => {
    e.preventDefault();
    saveDir = (await window.pywebview.api.choose_save_dir()) || saveDir;
    showFolder();
  });
});

function endpointFor(url) {
  const host = new URL(url).hostname;
  if (host.includes("facebook.com") || host.includes("fb.watch")) {
    return "/download/facebook";
  }
  if (host.includes("youtube.com") || host.includes("youtu.be")) {
    return "/download/youtube";
  }
  return null;
}

function filenameFrom(response, fallback) {
  const header = response.headers.get("content-disposition") || "";
  const match = header.match(/filename="?([^"]+)"?/);
  return match ? match[1] : fallback;
}

form.addEventListener("submit", async (event) => {
  event.preventDefault();
  const url = urlInput.value.trim();
  const endpoint = endpointFor(url);

  if (!endpoint) {
    status.textContent = "Only Facebook and YouTube links are supported.";
    return;
  }

  submitBtn.disabled = true;
  status.textContent = "Downloading… this can take a moment.";

  try {
    const response = await fetch(endpoint, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ url, save_dir: isDesktop() ? saveDir : null }),
    });

    if (!response.ok) {
      const error = await response.json();
      throw new Error(error.detail || "Download failed");
    }

    if (isDesktop()) {
      const result = await response.json();
      status.textContent = `Saved: ${result.saved_path}`;
      return;
    }

    const blob = await response.blob();
    const filename = filenameFrom(response, "video.mp4");
    const objectUrl = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = objectUrl;
    link.download = filename;
    link.click();
    URL.revokeObjectURL(objectUrl);

    status.textContent = `Saved: ${filename}`;
  } catch (err) {
    status.textContent = `Error: ${err.message}`;
  } finally {
    submitBtn.disabled = false;
  }
});
