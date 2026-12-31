# hcl-inventory.ps1 - ZetaOS Phase 0: hardware inventory, Windows side
# v1.1: encodage ASCII pur / pure ASCII encoding (PowerShell 5.1, sans BOM / BOM-less).
# Inventaire materiel cote Windows (GPU, CPU, memoire, Wi-Fi, audio, USB) avec identifiants.
# Produit rapport-hcl-windows.json et rapport-hcl-windows.md - the Linux-side script merges them.
[CmdletBinding()]
param(
    [string]$OutDir = "$PWD"
)

$ErrorActionPreference = "Continue"
$json = [ordered]@{
    collected = (Get-Date -Format "yyyy-MM-ddTHH:mm:ss")
    os         = (Get-CimInstance Win32_OperatingSystem | Select-Object Caption, Version, BuildNumber)
    devices    = @()
}

function Add-Section($key, $items) {
    $script:json.devices += [ordered]@{ class = $key; items = $items }
}

Add-Section "gpu"      (Get-CimInstance Win32_VideoController | Select-Object Name, AdapterCompatibility, PNPDeviceID, DriverVersion, VideoProcessor)
Add-Section "cpu"      (Get-CimInstance Win32_Processor | Select-Object Name, Manufacturer, NumberOfCores, NumberOfLogicalProcessors)
Add-Section "memory"   (Get-CimInstance Win32_PhysicalMemory | Select-Object Manufacturer, Capacity, Speed, ConfiguredClockSpeed, PartNumber)
Add-Section "wifi"     (Get-CimInstance Win32_NetworkAdapter -Filter "PhysicalAdapter=true AND NetEnabled=true" | Select-Object Name, PNPDeviceID)
Add-Section "audio"    (Get-CimInstance Win32_SoundDevice | Select-Object Name, PNPDeviceID, Status)
Add-Section "usb"      (Get-CimInstance Win32_USBController | Select-Object Name, PNPDeviceID)
Add-Section "storage"  (Get-CimInstance Win32_DiskDrive | Select-Object Model, Size, InterfaceType)

$jsonPath = Join-Path $OutDir "rapport-hcl-windows.json"
$json | ConvertTo-Json -Depth 5 | Out-File -FilePath $jsonPath -Encoding utf8

# ---- readable markdown side ----
$md = @()
$md += "# Rapport HCL - inventaire Windows | HCL report - Windows inventory"
$md += ""
$md += "Collecte le $($json.collected) | Collected on $($json.collected) - ZetaOS phase 0, geste HCL."
$md += ""
foreach ($section in $json.devices) {
    $md += "## $($section.class.ToUpperInvariant())"
    foreach ($item in $section.items) {
        $pairs = $item.PSObject.Properties | Where-Object { $_.Value } | ForEach-Object { "$($_.Name) : $($_.Value)" }
        $md += "- " + ($pairs -join " | ")
    }
    $md += ""
}
$mdPath = Join-Path $OutDir "rapport-hcl-windows.md"
$md | Out-File -FilePath $mdPath -Encoding utf8

Write-Host "Windows inventory written:"
Write-Host "  $jsonPath"
Write-Host "  $mdPath"
Write-Host "Then, inside the sandbox: bash hcl-inventory.sh /mnt/c/.../rapport-hcl-windows.json"
