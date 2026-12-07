param([Parameter(Mandatory=$true)][string]$Action, [Parameter(ValueFromRemainingArguments=$true)][string[]]$Paths)
$env:PSModulePath = (Join-Path $PSHOME "Modules") + [IO.Path]::PathSeparator + $env:PSModulePath
$ErrorActionPreference = 'Stop'
$root = Split-Path $PSScriptRoot
$localDir = Join-Path $root 'local'
$runtimeDir = Join-Path $root 'runtime'
$runner = Join-Path $runtimeDir 'python312\python.exe'
$desktop = [Environment]::GetFolderPath('DesktopDirectory')
$settingsFile = Join-Path $localDir 'settings.json'
$utf8 = New-Object Text.UTF8Encoding($false)
function Resolve-Runner {
    if (Test-Path -LiteralPath $runner) { return $runner }
    $destination = Split-Path $runner
    $null = New-Item -ItemType Directory -Force -Path $destination
    $zip = Join-Path $runtimeDir 'python-3.12.10.zip'
    $expected = '4acbed6dd1c744b0376e3b1cf57ce906f9dc9e95e68824584c8099a63025a3c3'
    if (!(Test-Path -LiteralPath $zip) -or (Get-FileHash -LiteralPath $zip).Hash -ne $expected) {
        Invoke-WebRequest -UseBasicParsing -Uri 'https://www.python.org/ftp/python/3.12.10/python-3.12.10-embed-amd64.zip' -OutFile "$zip.part"
        if ((Get-FileHash -LiteralPath "$zip.part").Hash -ne $expected) { throw 'Python archive checksum mismatch.' }
        Move-Item -LiteralPath "$zip.part" -Destination $zip -Force
    }
    Expand-Archive -LiteralPath $zip -DestinationPath $destination -Force
    [IO.File]::WriteAllLines((Join-Path $destination 'python312._pth'),@('python312.zip','.','..\..\scripts'),$utf8)
    return $runner
}
function Read-Options {
    $cfg = @{}
    if (Test-Path -LiteralPath $settingsFile) {
        (Get-Content -Raw -LiteralPath $settingsFile | ConvertFrom-Json).PSObject.Properties | ForEach-Object { $cfg[$_.Name]=$_.Value }
    }
    return $cfg
}
function Write-Shortcuts($base) {
    $shell = New-Object -ComObject WScript.Shell
    $targets = [ordered]@{'Play'='Play.bat';'Games'=$base;'Import Games'='ImportGames.bat';'Game Doctor'='GameDoctor.bat';'Backup'='Backup.bat';'Settings'='Settings.bat'}
    $manifest = @()
    foreach ($name in $targets.Keys) {
        $path = Join-Path $desktop ("RetroVault " + [char]0x2014 + " $name.lnk")
        $target = $targets[$name]
        if ($name -ne 'Games') { $target=Join-Path $root $target }
        $link = $shell.CreateShortcut($path)
        if ((Test-Path -LiteralPath $path) -and $link.TargetPath -ne $target) { Write-Warning "Existing shortcut preserved: $path"; continue }
        $link.TargetPath=$target
        $link.WorkingDirectory=$root
        $link.IconLocation=(Join-Path $root 'assets\RetroVault.ico')
        $link.Save()
        $manifest += @{path=$path;target=$target}
    }
    [IO.File]::WriteAllText((Join-Path $localDir 'shortcuts.json'),(ConvertTo-Json @($manifest)),$utf8)
}
try {
    $null = New-Item -ItemType Directory -Force -Path $localDir
    if ($Action -eq 'uninstall') {
        $manifest=Join-Path $localDir 'shortcuts.json'
        if (Test-Path -LiteralPath $manifest) {
            $shell=New-Object -ComObject WScript.Shell
            foreach($item in (Get-Content -Raw -LiteralPath $manifest | ConvertFrom-Json)) {
                if ((Split-Path $item.path) -eq $desktop -and (Split-Path $item.path -Leaf) -like 'RetroVault *.lnk' -and (Test-Path -LiteralPath $item.path) -and $shell.CreateShortcut($item.path).TargetPath -eq $item.target) {Remove-Item -LiteralPath $item.path}
            }
        }
        Write-Host 'Removed owned shortcuts. Your library, phone files and recovery data are preserved.'
        exit 0
    }
    $python=Resolve-Runner
    $console=Join-Path $PSScriptRoot 'console.py'
    if ($Action -eq 'settings') {
        Add-Type -AssemblyName System.Windows.Forms
        $cfg=Read-Options
        $screens=@([Windows.Forms.Screen]::AllScreens)
        for ($i=0;$i -lt $screens.Count;$i++) { Write-Host "$($i+1)  $($screens[$i].DeviceName) $($screens[$i].Bounds)" }
        $n=Read-Host 'Display number (Enter keeps current display)'
        if ($n) {
            if ([int]$n -lt 1 -or [int]$n -gt $screens.Count) { throw 'Invalid monitor number.' }
            $bounds=$screens[[int]$n-1].Bounds
            $cfg.x=$bounds.X+10
            $cfg.y=$bounds.Y+10
        }
        $folder=Read-Host 'Library directory (Enter keeps current location)'
        if ($folder) { $cfg.library=[IO.Path]::GetFullPath($folder) }
        $off=Read-Host 'Turn phone screen off while mirroring? y/n (Enter keeps setting)'
        if ($off) { $cfg.screen_off=($off -eq 'y') }
        $audio=Read-Host 'Sound output: phone, playback, or output (Enter keeps setting)'
        if ($audio -in @('phone','playback','output')) { $cfg.audio=$audio }
        [IO.File]::WriteAllText($settingsFile,(ConvertTo-Json $cfg),$utf8)
        Write-Shortcuts (& $python $console library)
        exit 0
    }
    if ($Action -eq 'import' -and !$Paths) {
        Add-Type -AssemblyName System.Windows.Forms
        $dialog=New-Object Windows.Forms.OpenFileDialog
        $dialog.Multiselect=$true
        $dialog.Filter='Supported ROMs|*.nes;*.sfc;*.smc;*.md;*.gen;*.sms;*.a26;*.gb;*.gbc;*.gba;*.ch8;*.zip'
        if ($dialog.ShowDialog() -ne 'OK') {exit 0}
        $Paths=$dialog.FileNames
    }
    & $python $console $Action @Paths
    if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }
    if ($Action -eq 'setup') { Write-Shortcuts (& $python $console library) }
    exit 0
} catch { Write-Host "RetroVault: $($_.Exception.Message)" -ForegroundColor Red; exit 1 }
