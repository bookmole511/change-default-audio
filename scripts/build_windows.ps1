$ErrorActionPreference = "Stop"

$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

python -m pip install --upgrade pip
python -m pip install -r requirements.txt pyinstaller

python -m PyInstaller --noconfirm WindowsAudioDeviceSwitcher.spec

$PortableDir = Join-Path $Root "dist\WindowsAudioDeviceSwitcher"
$PortableZip = Join-Path $Root "dist\WindowsAudioDeviceSwitcher-portable.zip"
if (Test-Path $PortableZip) {
    Remove-Item $PortableZip -Force
}
Compress-Archive -Path (Join-Path $PortableDir "*") -DestinationPath $PortableZip

$IsccCandidates = @(
    "${env:ProgramFiles(x86)}\Inno Setup 6\ISCC.exe",
    "$env:ProgramFiles\Inno Setup 6\ISCC.exe",
    "iscc"
)
$Iscc = $IsccCandidates | Where-Object { $_ -eq "iscc" -or (Test-Path $_) } | Select-Object -First 1
if (-not $Iscc) {
    throw "Inno Setup 6 was not found. Install it to build WindowsAudioDeviceSwitcher-Setup.exe."
}

& $Iscc (Join-Path $Root "installer\WindowsAudioDeviceSwitcher.iss")
Write-Host "Built $PortableZip"
Write-Host "Built installer\Output\WindowsAudioDeviceSwitcher-Setup.exe"
