<#
.SYNOPSIS
  PROPOSED, NOT YET RUN: Windows analyst workstation tools for NADF lessons.

.DESCRIPTION
  The Windows counterpart of lab/ansible/roles/nadf_analyst_base. It has not
  been run on any Windows machine: this project's test environment has no
  Windows guest. Run it first on a disposable copy of an approved Windows
  image, as an administrator, and record what happened in lab/README.md.

  Installs with winget: Wireshark, Python 3 and OpenSSL. curl.exe and
  nslookup ship with Windows 10 and 11. Windows has no dig or tcpdump; lessons
  give nslookup and Wireshark/dumpcap steps for Windows.

  Npcap, the capture driver Wireshark needs, is NOT installed here. Its free
  edition has no silent install ("Silent install is available only for Npcap
  OEM", Npcap Users' Guide). Install it once by hand when building the image,
  with loopback capture on and "Restrict driver access to Administrators"
  off, so the learner can capture without elevation; or use a licensed Npcap
  OEM build. The readiness check below reports whether it is there.

.PARAMETER LearnerUser
  Learner account that gets a work folder it owns. No password is set or read.

.PARAMETER Check
  Readiness check only; installs nothing.

.EXAMPLE
  .\Install-NadfAnalyst.ps1 -LearnerUser analyst
  .\Install-NadfAnalyst.ps1 -LearnerUser analyst -Check
#>
[CmdletBinding()]
param(
    [Parameter(Mandatory = $true)][string]$LearnerUser,
    [switch]$Check
)
$ErrorActionPreference = 'Stop'
$WorkDir = "C:\NADF\work\$LearnerUser"
$Packages = @('WiresharkFoundation.Wireshark', 'Python.Python.3.12', 'ShiningLight.OpenSSL.Light')

function Install-Tools {
    if (-not (Get-Command winget -ErrorAction SilentlyContinue)) {
        throw 'winget is not available; install the tools from the approved image or software store instead.'
    }
    foreach ($id in $Packages) {
        $listed = winget list --id $id --exact --accept-source-agreements 2>$null | Out-String
        if ($listed -notmatch [regex]::Escape($id)) {
            winget install --id $id --exact --silent --accept-package-agreements --accept-source-agreements
            if ($LASTEXITCODE -ne 0) { throw "winget could not install $id (exit $LASTEXITCODE)" }
        }
    }
    New-Item -ItemType Directory -Force -Path $WorkDir | Out-Null
    $acl = Get-Acl $WorkDir
    $acl.SetOwner([System.Security.Principal.NTAccount]$LearnerUser)
    $rule = New-Object System.Security.AccessControl.FileSystemAccessRule($LearnerUser, 'Modify', 'ContainerInherit,ObjectInherit', 'None', 'Allow')
    $acl.AddAccessRule($rule)
    Set-Acl -Path $WorkDir -AclObject $acl
}

function Test-Tools {
    $wireshark = Join-Path $env:ProgramFiles 'Wireshark'
    $checks = [ordered]@{
        'tshark'   = { & (Join-Path $wireshark 'tshark.exe') --version | Select-Object -First 1 }
        'dumpcap'  = { & (Join-Path $wireshark 'dumpcap.exe') -D }
        'curl'     = { curl.exe --version | Select-Object -First 1 }
        'nslookup' = { (Get-Command nslookup.exe).Source }
        'python'   = { py -3 --version }
        'openssl'  = { & (Join-Path $env:ProgramFiles 'OpenSSL-Win64\bin\openssl.exe') version }
        'npcap'    = { (Get-Service npcap).Status }
    }
    $failed = 0
    foreach ($name in $checks.Keys) {
        try { $out = & $checks[$name] 2>&1 | Out-String; "{0,-9} ok   {1}" -f $name, ($out.Trim() -split "`n")[0] }
        catch { $failed++; "{0,-9} FAIL {1}" -f $name, $_.Exception.Message }
    }
    $loop = try { & (Join-Path $wireshark 'dumpcap.exe') -D 2>&1 | Out-String } catch { '' }
    if ($loop -notmatch 'Loopback') { $failed++; 'loopback  FAIL no Npcap loopback adapter in dumpcap -D' } else { 'loopback  ok' }
    if (-not (Test-Path $WorkDir)) { $failed++; "work      FAIL $WorkDir missing" } else { "work      ok   $WorkDir" }
    'Capture as the learner still needs its own test: sign in as the learner and capture on the loopback adapter.'
    if ($failed) { throw "$failed readiness check(s) failed" }
}

if (-not $Check) { Install-Tools }
Test-Tools
