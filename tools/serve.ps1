# A minimal web server for this computer only (localhost). Serves the built viewer from web/dist and the model from web/public.
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$places = @((Join-Path $root 'web\dist'), (Join-Path $root 'web\public'))
if (-not (Test-Path (Join-Path $places[0] 'index.html'))) { Write-Host 'The viewer has not been built yet. Run "npm install" and "npm run build" in the folder "web" first.'; exit 1 }
$types = @{ '.html'='text/html; charset=utf-8'; '.js'='text/javascript'; '.css'='text/css'; '.json'='application/json'; '.webp'='image/webp'; '.jpg'='image/jpeg'; '.png'='image/png'; '.woff2'='font/woff2'; '.svg'='image/svg+xml'; '.txt'='text/plain'; '.bin'='application/octet-stream' }
$server = $null
foreach ($port in 8321..8340) { try { $server = New-Object System.Net.HttpListener; $server.Prefixes.Add("http://localhost:$port/"); $server.Start(); break } catch { $server = $null } }
if (-not $server) { Write-Host 'No free port was found. Close other programs and try again.'; exit 1 }
$url = "http://localhost:$port/"
Write-Host ''; Write-Host "  The campus is open at $url"; Write-Host '  Keep this window open while you look around. Close it to stop.'; Write-Host ''
if (-not $env:CAMPUS_NO_BROWSER) { Start-Process $url }
while ($server.IsListening) {
  $ctx = $server.GetContext(); $res = $ctx.Response
  try {
    $name = [Uri]::UnescapeDataString($ctx.Request.Url.AbsolutePath).TrimStart('/'); if ($name -eq '') { $name = 'index.html' }
    $file = $null
    foreach ($p in $places) { $try = [IO.Path]::GetFullPath((Join-Path $p $name)); if ($try.StartsWith($p) -and (Test-Path -LiteralPath $try -PathType Leaf)) { $file = $try; break } }
    if ($file) {
      $kind = $types[[IO.Path]::GetExtension($file).ToLower()]; if (-not $kind) { $kind = 'application/octet-stream' }
      $res.ContentType = $kind; $in = [IO.File]::OpenRead($file); $res.ContentLength64 = $in.Length
      try { $in.CopyTo($res.OutputStream, 262144) } finally { $in.Close() }
    } else { $res.StatusCode = 404 }
  } catch { } finally { try { $res.Close() } catch { } }
}
