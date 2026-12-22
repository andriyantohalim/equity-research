<#
.SYNOPSIS
Equity Research - Windows dependency installer.

.DESCRIPTION
Finds Python 3.11 or 3.12 (offering to install Python 3.12 with winget when it is
missing), then creates an isolated virtual environment and installs every pinned
Python dependency of the plugin through plugins\equity-research\scripts\runtime_profile.py.
An existing Python installation is never modified. macOS/Linux equivalent: scripts/install.sh

.PARAMETER Profile
full (default): analytics, reporting and guardrails.
dev: adds the test dependencies (source checkout only).

.PARAMETER VenvPath
Virtual environment directory. Defaults to .venv in the repository root.

.PARAMETER Python
Interpreter to use; must be Python 3.11 or 3.12. Without it the first supported
interpreter is used.

.PARAMETER Yes
Accept the Python 3.12 installation prompt without asking.

.PARAMETER NoPythonInstall
Never install Python; fail when no Python 3.11 or 3.12 is available.

.PARAMETER DryRun
Print the planned commands and exit without installing.

.EXAMPLE
powershell -ExecutionPolicy Bypass -File scripts\install.ps1

.EXAMPLE
powershell -ExecutionPolicy Bypass -File scripts\install.ps1 -Profile dev -VenvPath C:\Users\me\equity-research-venv
#>
[CmdletBinding()]
param(
    [ValidateSet('full', 'dev')]
    [string]$Profile = 'full',
    [string]$VenvPath,
    [string]$Python,
    [switch]$Yes,
    [switch]$NoPythonInstall,
    [switch]$DryRun,
    [switch]$Help
)

Set-StrictMode -Version Latest
$ErrorActionPreference = 'Stop'

$Root = Split-Path -Parent $PSScriptRoot
$Package = Join-Path $Root 'plugins\equity-research'
$RuntimeProfile = Join-Path $Package 'scripts\runtime_profile.py'
$Marker = '.equity-research-venv'

function Show-Usage {
    @'
Usage: scripts\install.ps1 [-Profile full|dev] [-VenvPath PATH] [-Python PATH] [-Yes] [-NoPythonInstall] [-DryRun] [-Help]

Creates an isolated virtual environment and installs the plugin's Python
dependencies with the pinned version constraints for the selected profile.
When no Python 3.11 or 3.12 interpreter is found, the script offers to install
Python 3.12 with winget and then continues with the installation.

  -Profile full|dev   full (default): analytics, reporting and guardrails.
                      dev: adds the test dependencies (source checkout only).
  -VenvPath PATH      Virtual environment directory (default: .venv).
  -Python PATH        Interpreter to use; must be Python 3.11 or 3.12.
  -Yes                Accept the Python 3.12 installation prompt.
  -NoPythonInstall    Never install Python; fail when 3.11 or 3.12 is absent.
  -DryRun             Print the planned commands and exit without installing.
  -Help               Show this help.

The installer never overwrites an existing environment. Run scripts\uninstall.ps1
for a clean removal first, or choose another path with -VenvPath.
'@ | Write-Host
}

function Fail {
    param([string]$Message)
    [Console]::Error.WriteLine("install.ps1: error: $Message")
    exit 1
}

function Write-Step {
    param([string]$Message)
    Write-Host "==> $Message"
}

function Get-PythonVersion {
    param([string]$Exe, [string[]]$Prefix)
    $probe = @()
    if ($Prefix) { $probe += $Prefix }
    # Keep the probe free of double quotes: Windows PowerShell 5.1 drops embedded
    # quotes when it builds the native command line, which made every probe fail.
    $probe += @('-c', "import sys; print('.'.join(map(str, sys.version_info[:2])))")
    # A wrong launcher version (for example 'py -3.11' when it is not installed)
    # writes to stderr; that must not become a terminating error.
    $previous = $ErrorActionPreference
    $ErrorActionPreference = 'Continue'
    try {
        $result = & $Exe @probe 2>$null
    } catch {
        return $null
    } finally {
        $ErrorActionPreference = $previous
    }
    if ($LASTEXITCODE -ne 0) { return $null }
    if (-not $result) { return $null }
    return (($result | Out-String).Trim())
}

function Find-InstalledPython {
    param([string]$Override)
    # An explicit -Python value is validated by the caller instead.
    if ($Override) {
        $version = Get-PythonVersion -Exe $Override -Prefix @()
        if (@('3.11', '3.12') -notcontains $version) { Fail "-Python '$Override' is not Python 3.11 or 3.12" }
        return @{ Exe = $Override; Prefix = @(); Version = $version }
    }
    $candidates = @(
        @('py', '-3.12'),
        @('py', '-3.11'),
        @('python3.12'),
        @('python3.11'),
        @('python'),
        @('python3')
    )
    foreach ($candidate in $candidates) {
        $exe = $candidate[0]
        $prefix = @()
        if ($candidate.Length -gt 1) { $prefix = $candidate[1..($candidate.Length - 1)] }
        if (-not (Get-Command $exe -ErrorAction SilentlyContinue)) { continue }
        $version = Get-PythonVersion -Exe $exe -Prefix $prefix
        if (@('3.11', '3.12') -contains $version) {
            return @{ Exe = $exe; Prefix = $prefix; Version = $version }
        }
    }
    # Standard python.org and winget install locations, which may not be on PATH yet.
    $known = @()
    if ($env:LOCALAPPDATA) {
        $known += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python312\python.exe')
        $known += (Join-Path $env:LOCALAPPDATA 'Programs\Python\Python311\python.exe')
    }
    if ($env:ProgramFiles) {
        $known += (Join-Path $env:ProgramFiles 'Python312\python.exe')
        $known += (Join-Path $env:ProgramFiles 'Python311\python.exe')
    }
    $known += @('C:\Python312\python.exe', 'C:\Python311\python.exe')
    foreach ($path in $known) {
        if (-not (Test-Path -LiteralPath $path -PathType Leaf)) { continue }
        $version = Get-PythonVersion -Exe $path -Prefix @()
        if (@('3.11', '3.12') -contains $version) {
            return @{ Exe = $path; Prefix = @(); Version = $version }
        }
    }
    return $null
}

if ($Help) { Show-Usage; exit 0 }

if (-not (Test-Path -LiteralPath $Package -PathType Container)) { Fail "plugin package not found at $Package" }
if (-not (Test-Path -LiteralPath $RuntimeProfile -PathType Leaf)) { Fail "missing $RuntimeProfile" }

if (-not $VenvPath) { $VenvPath = Join-Path $Root '.venv' }
if (-not [System.IO.Path]::IsPathRooted($VenvPath)) { $VenvPath = Join-Path (Get-Location).Path $VenvPath }

# Python 3.11 and 3.12 are the supported runtimes (see runtime_profile.py).
if ($Python) {
    $resolved = Get-Command $Python -ErrorAction SilentlyContinue
    if (-not $resolved -and -not (Test-Path -LiteralPath $Python)) { Fail "-Python '$Python' was not found" }
}

$found = Find-InstalledPython -Override $Python
if (-not $found) {
    # No supported interpreter: offer the platform installer instead of stopping.
    if ($NoPythonInstall) {
        Fail "no Python 3.11 or 3.12 found and -NoPythonInstall was given. Install Python 3.12 from https://www.python.org/downloads/ (tick 'Add python.exe to PATH') or pass -Python PATH."
    }
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        Fail "no Python 3.11 or 3.12 found and winget is not available. Install Python 3.12 from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then rerun this script or pass -Python PATH."
    }
    $wingetArguments = @('install', '--id', 'Python.Python.3.12', '-e', '--scope', 'user', '--accept-package-agreements', '--accept-source-agreements')
    if ($DryRun) {
        Write-Host 'Python:      not found'
        Write-Host "Would run:   winget $($wingetArguments -join ' ')"
        Write-Host "Then:        re-run this script to create $VenvPath with the $Profile profile"
        exit 0
    }
    if (-not $Yes) {
        if ([Console]::IsInputRedirected) {
            Fail 'no interactive terminal for the Python 3.12 prompt. Rerun with -Yes to install Python 3.12 automatically, or install it manually.'
        }
        try {
            $answer = Read-Host 'Python 3.11 or 3.12 was not found. Install Python 3.12 with winget now? [Y/n]'
        } catch {
            $answer = 'n'
        }
        if (@('', 'y', 'yes') -notcontains ("$answer").Trim().ToLowerInvariant()) {
            Fail 'Python installation declined. Install Python 3.12 manually (or run with -Yes), then rerun this script.'
        }
    }
    Write-Step 'Installing Python 3.12 with winget (this may take a few minutes)'
    try {
        & winget @wingetArguments
    } catch {
        Fail "winget could not start: $($_.Exception.Message)"
    }
    $found = Find-InstalledPython
    if (-not $found) {
        Fail "winget could not install Python 3.12. Review the output above, or install Python 3.12 from https://www.python.org/downloads/ (tick 'Add python.exe to PATH'), then rerun this script."
    }
}

$selectedExe = $found.Exe
$selectedPrefix = $found.Prefix
$selectedVersion = $found.Version

$venvProbe = @()
if ($selectedPrefix) { $venvProbe += $selectedPrefix }
$venvProbe += @('-c', 'import venv, ensurepip')
$venvProbeExit = 1
try {
    & $selectedExe @venvProbe | Out-Null
    $venvProbeExit = $LASTEXITCODE
} catch {
    $venvProbeExit = 1
}
if ($venvProbeExit -ne 0) {
    Fail "$selectedExe cannot create a virtual environment with pip (venv/ensurepip missing). Reinstall Python 3.12 and rerun this script."
}

if ($Profile -eq 'dev') {
    $constraintName = "ci-$selectedVersion.txt"
} else {
    $constraintName = "runtime-$selectedVersion.txt"
}
$constraints = Join-Path $Package "constraints\$constraintName"
if (-not (Test-Path -LiteralPath $constraints -PathType Leaf)) { Fail "missing reviewed constraints file: $constraints" }

if (Test-Path -LiteralPath $VenvPath) {
    if (Test-Path -LiteralPath (Join-Path $VenvPath $Marker)) {
        Fail "$VenvPath already exists. Run scripts\uninstall.ps1 for a clean removal, or pass -VenvPath PATH."
    }
    Fail "$VenvPath already exists and was not created by this installer. Remove it yourself or pass -VenvPath PATH."
}

$setupCommand = @()
$setupCommand += $selectedPrefix
$setupCommand += @($RuntimeProfile, 'setup', '--profile', $Profile, '--venv', $VenvPath, '--install', '--constraints', $constraints)

if ($DryRun) {
    Write-Host "Python:      $selectedExe $($selectedPrefix -join ' ') ($selectedVersion)"
    Write-Host "Profile:     $Profile"
    Write-Host "Constraints: $constraints"
    Write-Host "Venv:        $VenvPath"
    Write-Host "Would run:   $selectedExe $($setupCommand -join ' ')"
    exit 0
}

Write-Step "Installing the $Profile runtime with Python $selectedVersion into $VenvPath"
try {
    & $selectedExe @setupCommand
} catch {
    Fail "dependency installation failed: $($_.Exception.Message)"
}
if ($LASTEXITCODE -ne 0) {
    Fail "dependency installation failed. Remove the partial environment with scripts\uninstall.ps1 -Yes -Force and review the pip output above."
}

$venvPython = Join-Path $VenvPath 'Scripts\python.exe'
if (-not (Test-Path -LiteralPath $venvPython -PathType Leaf)) { Fail "expected virtual-environment interpreter at $venvPython" }

$markerLines = @(
    "profile=$Profile",
    "python=$selectedVersion",
    "root=$Root",
    "created=$((Get-Date).ToUniversalTime().ToString('yyyy-MM-ddTHH:mm:ssZ'))"
)
Set-Content -LiteralPath (Join-Path $VenvPath $Marker) -Value $markerLines -Encoding ASCII

Write-Step 'Verifying installed dependencies'
$doctor = & $venvPython -I $RuntimeProfile doctor --require $Profile
if ($LASTEXITCODE -ne 0) {
    ($doctor | Out-String) | Write-Host
    Fail "runtime verification failed; the '$Profile' profile is not satisfied"
}

Write-Host ''
Write-Host "Installed the $Profile runtime in:"
Write-Host "  $VenvPath"
Write-Host ''
Write-Host 'Next steps:'
Write-Host "  Activate:   $VenvPath\Scripts\Activate.ps1"
Write-Host "              (if script execution is blocked, call `"$venvPython`" directly)"
Write-Host "  Verify:     `"$venvPython`" -I `"$RuntimeProfile`" doctor --require $Profile"
Write-Host "  Try it:     cd `"$Package`"; `"$venvPython`" scripts\research.py run --input examples\synthetic.json --out output"
Write-Host "  Uninstall:  powershell -ExecutionPolicy Bypass -File `"$Root\scripts\uninstall.ps1`""
Write-Host ''
Write-Host 'Host plugin registration (GitHub Copilot / ChatGPT) is separate: see docs\installation.md.'
Write-Host 'All output is general research only; no investment recommendations, personalized advice or trade execution.'

