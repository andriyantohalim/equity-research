<#
.SYNOPSIS
Equity Research - Windows uninstaller.

.DESCRIPTION
Removes the virtual environment created by scripts\install.ps1 and the generated
Python caches so the checkout is clean for a fresh installation. Source files,
git history and research snapshots are never touched. macOS/Linux equivalent:
scripts/uninstall.sh

.PARAMETER VenvPath
Virtual environment directory. Defaults to .venv in the repository root.

.PARAMETER Yes
Do not ask for confirmation.

.PARAMETER Force
Remove the directory even without the installer marker file.

.PARAMETER PurgeOutput
Also delete generated research output directories (.\output and
plugins\equity-research\output).

.EXAMPLE
powershell -ExecutionPolicy Bypass -File scripts\uninstall.ps1

.EXAMPLE
powershell -ExecutionPolicy Bypass -File scripts\uninstall.ps1 -Yes -PurgeOutput
#>
[CmdletBinding()]
param(
    [string]$VenvPath,
    [switch]$Yes,
    [switch]$Force,
    [switch]$PurgeOutput,
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Root = Split-Path -Parent $PSScriptRoot
$Package = Join-Path $Root 'plugins\equity-research'
$Marker = '.equity-research-venv'
$CacheNames = @('__pycache__', '.ruff_cache', '.hypothesis', '.pytest_cache', '.mypy_cache')

function Show-Usage {
    @'
Usage: scripts\uninstall.ps1 [-VenvPath PATH] [-Yes] [-Force] [-PurgeOutput] [-Help]

Removes the virtual environment created by scripts\install.ps1, plus generated
Python caches (__pycache__, .ruff_cache, .hypothesis, .pytest_cache, .mypy_cache,
.coverage*), leaving a clean state for reinstallation.

  -VenvPath PATH   Virtual environment directory (default: .venv).
  -Yes             Do not ask for confirmation.
  -Force           Remove the directory even without the installer marker file.
  -PurgeOutput     Also delete generated research output directories
                   (.\output and plugins\equity-research\output).
  -Help            Show this help.

Only a directory that carries the installer marker is deleted by default.
Git history, source files and snapshots are not modified. Host plugin
registration is removed in the host (see docs\installation.md).
'@ | Write-Host
}

function Fail {
    param([string]$Message)
    [Console]::Error.WriteLine("uninstall.ps1: error: $Message")
    exit 1
}

function Write-Step {
    param([string]$Message)
    Write-Host "==> $Message"
}

if ($Help) { Show-Usage; exit 0 }

if (-not $VenvPath) { $VenvPath = Join-Path $Root '.venv' }
if (-not [System.IO.Path]::IsPathRooted($VenvPath)) { $VenvPath = Join-Path (Get-Location).Path $VenvPath }

$full = [System.IO.Path]::GetFullPath($VenvPath).TrimEnd('\', '/')
$rootFull = [System.IO.Path]::GetFullPath($Root).TrimEnd('\', '/')
$homeFull = [System.IO.Path]::GetFullPath($env:USERPROFILE).TrimEnd('\', '/')
$driveRoot = [System.IO.Path]::GetPathRoot($full).TrimEnd('\', '/')

if ($full -eq $driveRoot) { Fail "refusing to remove the drive root $full" }
if ($full -eq $rootFull) { Fail 'refusing to remove the repository root' }
if ($full -eq $homeFull) { Fail 'refusing to remove the home directory' }

if ((Test-Path -LiteralPath $full) -and (-not $Force) -and (-not (Test-Path -LiteralPath (Join-Path $full $Marker) -PathType Leaf))) {
    Fail "$full was not created by scripts\install.ps1 (marker $Marker missing). Pass -Force to remove it anyway."
}

if (-not $Yes) {
    $answer = Read-Host "Remove $full and generated Python caches under $rootFull? [y/N]"
    if (@('y', 'yes') -notcontains ("$answer").Trim().ToLowerInvariant()) {
        Write-Host 'Aborted; nothing was removed.'
        exit 0
    }
}

$removed = $false

if (Test-Path -LiteralPath $full) {
    Remove-Item -LiteralPath $full -Recurse -Force
    Write-Step "Removed virtual environment: $full"
    $removed = $true
}

# Skip git metadata and any virtual environment other than the one removed above.
$topDirs = @(Get-ChildItem -LiteralPath $Root -Directory -Force -ErrorAction SilentlyContinue | Where-Object {
    ($_.Name -ne '.git') -and (-not (Test-Path -LiteralPath (Join-Path $_.FullName 'pyvenv.cfg')))
})

foreach ($dir in $topDirs) {
    $caches = @(Get-ChildItem -LiteralPath $dir.FullName -Directory -Recurse -Force -ErrorAction SilentlyContinue |
        Where-Object { $CacheNames -contains $_.Name })
    foreach ($cache in $caches) {
        Remove-Item -LiteralPath $cache.FullName -Recurse -Force -ErrorAction SilentlyContinue
        Write-Step "Removed cache: $($cache.FullName.Substring($rootFull.Length + 1))"
        $removed = $true
    }
    $coverage = @(Get-ChildItem -LiteralPath $dir.FullName -File -Recurse -Force -Filter '.coverage*' -ErrorAction SilentlyContinue)
    foreach ($file in $coverage) {
        Remove-Item -LiteralPath $file.FullName -Force -ErrorAction SilentlyContinue
        Write-Step "Removed coverage data: $($file.FullName.Substring($rootFull.Length + 1))"
        $removed = $true
    }
}

$rootCoverage = @(Get-ChildItem -LiteralPath $Root -File -Force -Filter '.coverage*' -ErrorAction SilentlyContinue)
foreach ($file in $rootCoverage) {
    Remove-Item -LiteralPath $file.FullName -Force -ErrorAction SilentlyContinue
    Write-Step "Removed coverage data: $($file.Name)"
    $removed = $true
}

if ($PurgeOutput) {
    foreach ($outputDir in @((Join-Path $Root 'output'), (Join-Path $Package 'output'))) {
        if (Test-Path -LiteralPath $outputDir) {
            Remove-Item -LiteralPath $outputDir -Recurse -Force
            Write-Step "Removed generated output: $outputDir"
            $removed = $true
        }
    }
}

if (-not $removed) {
    Write-Host 'Nothing to remove; the checkout is already clean.'
    exit 0
}

Write-Host ''
Write-Host 'Uninstall complete. The source checkout, git history and committed files are unchanged.'
Write-Host ''
Write-Host "  Reinstall: powershell -ExecutionPolicy Bypass -File `"$Root\scripts\install.ps1`""
Write-Host ''
Write-Host 'If the plugin is still registered in GitHub Copilot or ChatGPT, remove it in the'
Write-Host 'host (Customize > Installed, or Plugins) and keep the marketplace only if you'
Write-Host 'still need it. See docs\installation.md.'

