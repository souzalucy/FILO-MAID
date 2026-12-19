$ErrorActionPreference = 'Stop'

$Root = (Resolve-Path (Join-Path $PSScriptRoot '..')).Path
$Python312 = 'C:\Users\souza\AppData\Local\Programs\Python\Python312\python.exe'
if (-not (Test-Path -LiteralPath $Python312)) {
    throw "Python 3.12 nao encontrado em $Python312"
}

$Venv = Join-Path $env:TEMP 'filomaid-build-venv'
$VenvPython = Join-Path $Venv 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $VenvPython)) {
    & $Python312 -m venv $Venv
}
& $VenvPython -m pip install --upgrade pyinstaller numpy | Out-Host

$VersionLine = Select-String -Path (Join-Path $Root 'filomaid\version.py') -Pattern '^VERSION = "([^"]+)"' | Select-Object -First 1
if (-not $VersionLine) {
    throw "Nao foi possivel ler VERSION em filomaid/version.py"
}
$Version = $VersionLine.Matches[0].Groups[1].Value

$BuildWork = Join-Path $Root 'build\pyinstaller'
$Dist = Join-Path $Root 'dist'
New-Item -ItemType Directory -Force -Path $BuildWork | Out-Null
New-Item -ItemType Directory -Force -Path $Dist | Out-Null
$Frontend = Join-Path $Root 'frontend'
$PhraseCsv = Join-Path $Root 'homologos_frases_para_embedding.csv'
$RelationsCsv = Join-Path $Root 'homologos_relacoes_estados.csv'

Push-Location $Root
try {
    & $VenvPython -m PyInstaller `
        --noconfirm --clean --onefile --windowed `
        --name filomaid `
        --paths $Root `
        --collect-submodules filomaid `
        --add-data "$Frontend;frontend" `
        --add-data "$PhraseCsv;." `
        --add-data "$RelationsCsv;." `
        --exclude-module numba `
        --distpath $Dist `
        --workpath $BuildWork `
        --specpath $BuildWork `
        run_filomaid.py
    if ($LASTEXITCODE -ne 0) {
        throw "PyInstaller falhou com codigo $LASTEXITCODE"
    }
} finally {
    Pop-Location
}

$Bundle = Join-Path $Dist 'filomaid-windows'
if (Test-Path -LiteralPath $Bundle) {
    Remove-Item -LiteralPath $Bundle -Recurse -Force
}
New-Item -ItemType Directory -Force -Path $Bundle | Out-Null
New-Item -ItemType Directory -Force -Path (Join-Path $Bundle 'dados') | Out-Null

Copy-Item -LiteralPath (Join-Path $Dist 'filomaid.exe') -Destination $Bundle -Force
Copy-Item -LiteralPath (Join-Path $Root 'LEIA-ME-TESTERS.txt') -Destination (Join-Path $Bundle 'LEIA-ME.txt') -Force
$DataFiles = @(
    'homologos_matriz_presenca.csv',
    'homologos_frases_para_embedding.csv',
    'homologos_relacoes_estados.csv',
    'homologos_relacoes_estados_NOTES.md'
)
foreach ($Name in $DataFiles) {
    Copy-Item -LiteralPath (Join-Path $Root $Name) -Destination (Join-Path $Bundle 'dados') -Force
}
$ManualFiles = @(
    'MANUAL_USUARIO_ALPHA_1.1.md',
    'MANUAL_USUARIO_ALPHA_1.1.html'
)
foreach ($Name in $ManualFiles) {
    $Source = Join-Path $Root $Name
    if (Test-Path -LiteralPath $Source) {
        Copy-Item -LiteralPath $Source -Destination $Bundle -Force
    }
}
Set-Content -LiteralPath (Join-Path $Bundle 'VERSION.txt') -Value "FILO MAID $Version" -Encoding ASCII

$Zip = Join-Path $Dist 'filomaid-windows.zip'
if (Test-Path -LiteralPath $Zip) {
    Remove-Item -LiteralPath $Zip -Force
}
Compress-Archive -Path $Bundle -DestinationPath $Zip -CompressionLevel Optimal -Force
$VersionedZip = Join-Path $Dist "filomaid-windows-$Version.zip"
Copy-Item -LiteralPath $Zip -Destination $VersionedZip -Force
$VersionedExe = Join-Path $Dist "filomaid-$Version.exe"
Copy-Item -LiteralPath (Join-Path $Dist 'filomaid.exe') -Destination $VersionedExe -Force

Write-Output "EXE:  $(Join-Path $Dist 'filomaid.exe')"
Write-Output "ZIP:  $Zip"
Write-Output "VERSIONED ZIP: $VersionedZip"
Write-Output "VERSIONED EXE: $VersionedExe"
Write-Output "BUNDLE: $Bundle"
