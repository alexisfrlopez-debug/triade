# setup-wsl2-fedora.ps1 - ZetaOS Phase 0 sandbox installer (Windows side)
# v1.2: image WSL officielle - depuis Fedora 41, Fedora publie l'image WSL au
#       format Fedora-WSL-Base-N-*.x86_64.wsl (flux tar.xz + configuration
#       de distribution) ; v1.1 cherchait encore le suffixe .tar.gz et
#       s'arretait sur Fedora 44 ("No Fedora-WSL-Base image found").
#       Le crible accepte desormais .wsl, .tar.xz et .tar.gz ; l'import
#       retombe sur "wsl --install --from-file" si "wsl --import" refuse
#       le fichier .wsl.
# v1.1: encodage ASCII pur / pure ASCII encoding - PowerShell 5.1 parses a
#       BOM-less ASCII file safely on every Windows code page (v1.0 UTF-8
#       sans BOM cassait l'analyse / broke parsing).
# Etablit la distro WSL2 dediee ZetaOS-P0 a partir de l'image WSL officielle
# de Fedora. / Sets up the dedicated ZetaOS-P0 WSL2 distro from the official
# Fedora WSL image. Neutral project tooling - no token is displayed, none is
# committed.

[CmdletBinding()]
param(
    [string]$DistroName = "ZetaOS-P0",
    [int]$FedoraRelease = 44,
    [string]$InstallDir = "$env:LOCALAPPDATA\ZetaOS-P0",
    [string]$Mirror = "https://download.fedoraproject.org/pub/fedora/linux/releases"
)

$ErrorActionPreference = "Stop"
$ProgressPreference = "SilentlyContinue"
try {
    [Net.ServicePointManager]::SecurityProtocol = [Net.ServicePointManager]::SecurityProtocol -bor [Net.SecurityProtocolType]::Tls12
} catch {}

function Assert-Wsl {
    try { wsl --status | Out-Null }
    catch { throw "WSL is not available. Install it first: wsl --install (Windows 10 2004+ / Windows 11)." }
    wsl --set-default-version 2 | Out-Null
    Write-Host "[1/5] WSL2 present, default version set to 2." -ForegroundColor Green
}

function Test-DistroExists([string]$name) {
    $list = (wsl -l -q) 2>$null
    return ($list -replace "`0","") -match [regex]::Escape($name)
}

function Get-FedoraWslImage([int]$release, [string]$mirror) {
    # The official Fedora WSL base images live under releases/N/Container/x86_64/images/.
    # Since Fedora 41 the image ships as Fedora-WSL-Base-N-*.x86_64.wsl (a tar.xz
    # stream carrying wsl-distribution.conf); older releases shipped .tar.xz or
    # .tar.gz. All three shapes are tried, newest build wins.
    $indexUrl = "$mirror/$release/Container/x86_64/images/"
    Write-Host "[2/5] Reading image index: $indexUrl"
    $html = (Invoke-WebRequest -Uri $indexUrl -UseBasicParsing).Content
    if ($html -is [byte[]]) { $html = [Text.Encoding]::UTF8.GetString($html) }
    $latest = $null
    foreach ($shape in @(
        "Fedora-WSL-Base-$release-[\d.]+\.\d+\.x86_64\.wsl",
        "Fedora-WSL-Base-$release-[\d.]+\.\d+\.x86_64\.tar\.xz",
        "Fedora-WSL-Base-$release-[\d.]+\.\d+\.x86_64\.tar\.gz")) {
        $m = [regex]::Matches($html, $shape)
        if ($m.Count -ge 1) {
            $latest = ($m | ForEach-Object { $_.Value } | Sort-Object -Unique | Select-Object -Last 1)
            break
        }
    }
    if (-not $latest) {
        $seen = @([regex]::Matches($html, "[A-Za-z0-9._-]+\.(?:wsl|tar\.xz|tar\.gz)") |
            ForEach-Object { $_.Value } | Sort-Object -Unique)
        $hint = if ($seen.Count -ge 1) { ($seen -join ', ') } else { "none - the index page may be unreachable or its layout changed" }
        throw "No Fedora-WSL-Base image found for Fedora $release at $indexUrl. Image files seen: $hint"
    }
    Write-Host "[2/5] Found: $latest"
    return @{ Url = "$indexUrl$latest"; Name = $latest }
}

# --- main ---
Assert-Wsl

if (Test-DistroExists $DistroName) {
    Write-Host "[2/5] Distro '$DistroName' already exists - skipping import (remove it with: wsl --unregister $DistroName to start over)." -ForegroundColor Yellow
}
else {
    $image = Get-FedoraWslImage -release $FedoraRelease -mirror $Mirror
    Write-Host "[3/5] Downloading official Fedora WSL image:" $image.Url
    if (-not (Test-Path $InstallDir)) { New-Item -ItemType Directory -Path $InstallDir | Out-Null }
    $localImage = Join-Path $env:TEMP $image.Name
    Invoke-WebRequest -Uri $image.Url -OutFile $localImage -UseBasicParsing
    Write-Host "[4/5] Importing into '$DistroName' at $InstallDir"
    $imported = $false
    wsl --import $DistroName $InstallDir $localImage --version 2
    if ($LASTEXITCODE -eq 0 -and (Test-DistroExists $DistroName)) { $imported = $true }
    elseif (Test-DistroExists $DistroName) {
        # import failed but left a half-registered distro - clean it before the retry
        wsl --unregister $DistroName
    }
    if (-not $imported -and ([IO.Path]::GetExtension($localImage) -eq ".wsl")) {
        Write-Host "wsl --import declined the .wsl file - retrying with 'wsl --install --from-file'." -ForegroundColor Yellow
        wsl --install --from-file $localImage --name $DistroName --location $InstallDir --no-launch
        if ($LASTEXITCODE -eq 0 -and (Test-DistroExists $DistroName)) { $imported = $true }
        if ($imported) {
            Write-Host "Note: distro registered via --from-file; a first-run setup may appear on the next launch - the kit scripts run as root (wsl -d $DistroName -u root)." -ForegroundColor Yellow
        }
    }
    if (-not $imported) {
        throw "Import of '$DistroName' failed (last exit code $LASTEXITCODE). If the .wsl format was refused, update WSL first (wsl --update) and rerun."
    }
    Remove-Item $localImage -ErrorAction SilentlyContinue
}

Write-Host "[5/5] Done. Next steps (see README.md):" -ForegroundColor Green
Write-Host "  wsl -d $DistroName"
Write-Host "  # then, inside the distro:"
Write-Host "  bash bootstrap-sandbox.sh"
Write-Host "  cp sandbox.env.example sandbox.env   # set ZETA_REPO_URL / TRIADE_REPO_URL"
Write-Host "  bash install-zeta-latest.sh"
Write-Host "  bash hcl-inventory.sh"
Write-Host "  bash games-screening.sh"
