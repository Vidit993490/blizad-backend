# Starts the whole Website Builder stack for LOCAL testing, each piece in its own window:
#   renderer preview server :8787, renderer worker, API :8000, Python worker, Blizad dev server :5173
# Usage (PowerShell, from website-builder\):   .\dev-local.ps1
# Prerequisites: migrations 0001 + 0002 applied, wb_renderer password set, api\.env filled in (see api\.env.example).
# The renderer password is asked for here, held only in this process's environment, and never written to disk.

$ErrorActionPreference = "Stop"
$here = Split-Path -Parent $MyInvocation.MyCommand.Path
$blizad = Join-Path (Split-Path -Parent $here) "blizad"
$python = Join-Path $here "api\.venv\Scripts\python.exe"

foreach ($p in @($python, (Join-Path $here "api\.env"), (Join-Path $blizad "package.json"))) {
  if (-not (Test-Path $p)) { throw "Missing: $p" }
}

# Ports must be free, otherwise a half-old stack would answer and confuse the test.
foreach ($port in 8787, 8000, 5173) {
  if (Get-NetTCPConnection -LocalPort $port -State Listen -ErrorAction SilentlyContinue) {
    throw "Port $port is already in use. Close whatever is using it (or the old windows from a previous run) and retry."
  }
}

$secure = Read-Host "Renderer DB URL (postgresql://wb_renderer.<ref>:<password>@<host>:5432/postgres)" -AsSecureString
$url = [System.Net.NetworkCredential]::new("", $secure).Password   # works on Windows PowerShell 5.1 and 7
if (-not $url.StartsWith("postgres")) { throw "That does not look like a postgres connection string." }

$env:RENDERER_DATABASE_URL = $url
$env:APP_ORIGIN = "http://localhost:5173"
$env:PREVIEW_BASE_URL = "http://localhost:8787"
$env:BUILDS_DIR = Join-Path $here "renderer\.builds-local"

function Start-Window($title, $dir, $command) {
  Start-Process powershell -WorkingDirectory $dir -ArgumentList "-NoExit", "-Command", "`$Host.UI.RawUI.WindowTitle = '$title'; $command"
}

# Only the renderer processes get the database URL: start them first, then remove it from this environment.
Start-Window "renderer: previews :8787" (Join-Path $here "renderer") "node server.js"
Start-Window "renderer: worker" (Join-Path $here "renderer") "node worker.js"
Remove-Item Env:RENDERER_DATABASE_URL

Start-Window "api :8000" (Join-Path $here "api") "& '$python' -m uvicorn app.main:app --port 8000"
Start-Window "python worker" (Join-Path $here "api") "& '$python' worker.py"

$env:VITE_BUILDER_API_URL = "http://localhost:8000"
$env:VITE_TURNSTILE_SITE_KEY = "1x00000000000000000000AA"   # Cloudflare's always-pass TEST key, local only
Start-Window "blizad :5173" $blizad "npm run dev"

Write-Host ""
Write-Host "Started 5 windows. Give them ~15 seconds, then open: http://localhost:5173/website-builder"
Write-Host "Each real build makes 4-8 LLM calls on your OpenRouter account. Close the windows to stop everything."
