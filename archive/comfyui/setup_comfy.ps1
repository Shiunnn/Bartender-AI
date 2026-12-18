$ErrorActionPreference = 'Stop'
$base = Join-Path (Split-Path (Split-Path $PSScriptRoot)) '.comfy'
$portable = Join-Path $base 'ComfyUI_windows_portable'
$python = Join-Path $portable 'python_embeded\python.exe'
$main = Join-Path $portable 'ComfyUI\main.py'
$null = New-Item -ItemType Directory -Force -Path $base

function Get-VerifiedFile($url, $file, $sha) {
    if ($sha -notmatch '^[a-f0-9]{64}$') { throw 'Missing SHA256' }
    if (Test-Path -LiteralPath $file) {
        if ((Get-FileHash $file).Hash -ne $sha) { throw "Existing file SHA256 mismatch: $file" }
        return
    }
    $tmp = "$file.part"
    & curl.exe -fL --proto '=https' --proto-redir '=https' -C - -o $tmp $url
    if ($LASTEXITCODE -ne 0) { throw "Download failed. Kept $tmp" }
    if ((Get-FileHash $tmp).Hash -ne $sha) { throw "SHA256 mismatch: $tmp" }
    Move-Item -LiteralPath $tmp -Destination $file
}

if (!(Test-Path $python) -or !(Test-Path $main) -or !(Test-Path "$base\release.json")) {
    $meta = "$base\asset.json"
    if (!(Test-Path $meta)) {
        $release = Invoke-RestMethod 'https://api.github.com/repos/Comfy-Org/ComfyUI/releases/latest'
        $asset = $release.assets | Where-Object name -eq 'ComfyUI_windows_portable_nvidia.7z'
        if (!$asset.digest) { throw 'Official NVIDIA archive unavailable or no digest' }
        @{version=$release.tag_name;url=$asset.browser_download_url;sha=$asset.digest.Substring(7)} |
            ConvertTo-Json | Set-Content $meta -Encoding ascii
    }
    $info = Get-Content $meta -Raw | ConvertFrom-Json
    if ($info.url -notmatch '^https://github.com/Comfy-Org/ComfyUI/releases/download/[^/]+/ComfyUI_windows_portable_nvidia.7z$') { throw 'Unexpected release URL' }
    $archive = "$base\portable.7z"
    Get-VerifiedFile $info.url $archive $info.sha
    if (Test-Path 'C:\Program Files\7-Zip\7z.exe') {
        & 'C:\Program Files\7-Zip\7z.exe' x $archive "-o$base" -y
    } else {
        & tar.exe -xf $archive -C $base
    }
    if ($LASTEXITCODE -or !(Test-Path $main) -or !(Test-Path $python)) { throw 'Extraction failed. Keep archive.' }
    Copy-Item $meta "$base\release.json"
}
& $python -s -c "import torch; print(torch.__version__,torch.version.cuda,torch.cuda.get_device_name(0)); assert torch.cuda.is_available() and '4060' in torch.cuda.get_device_name(0)"
if ($LASTEXITCODE) { throw 'CUDA check failed' }
$model = 'sd_xl_base_1.0.safetensors'
Get-VerifiedFile "https://huggingface.co/stabilityai/stable-diffusion-xl-base-1.0/resolve/main/$model" "$portable\ComfyUI\models\checkpoints\$model" '31e35c80fc4829d14f90153f4c74cd59c90b779f6afe05a74cd6120b893f7e5b'
Write-Output 'SDXL SHA256 PASS'
if (Get-NetTCPConnection -LocalPort 8188 -State Listen -ErrorAction SilentlyContinue) { throw 'Port 8188 in use' }
Push-Location $portable
try {
    & $python -s $main --listen 127.0.0.1 --port 8188 --disable-auto-launch --disable-all-custom-nodes --lowvram --fp16-unet --preview-method none
} finally { Pop-Location }
