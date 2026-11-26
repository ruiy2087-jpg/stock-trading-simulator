$ErrorActionPreference = 'Stop'
$project = Split-Path $PSScriptRoot -Parent
$packageDir = Join-Path $project 'work\windows-sdk'
$destination = Join-Path $PSScriptRoot 'bin'
New-Item -ItemType Directory -Path $packageDir,$destination -Force | Out-Null

$version = '1.0.4370.26'
$package = Join-Path $packageDir "webview2.$version.nupkg"
if (-not (Test-Path -LiteralPath $package)) {
    $download = "$package.download"
    Invoke-WebRequest -Uri "https://api.nuget.org/v3-flatcontainer/microsoft.web.webview2/$version/microsoft.web.webview2.$version.nupkg" -OutFile $download -TimeoutSec 60
    Move-Item -LiteralPath $download -Destination $package
}

Add-Type -AssemblyName System.IO.Compression.FileSystem
$items = @{
    'lib/net462/Microsoft.Web.WebView2.Core.dll' = 'Microsoft.Web.WebView2.Core.dll'
    'lib/net462/Microsoft.Web.WebView2.WinForms.dll' = 'Microsoft.Web.WebView2.WinForms.dll'
    'runtimes/win-x64/native/WebView2Loader.dll' = 'WebView2Loader.dll'
    'LICENSE.txt' = 'WebView2-LICENSE.txt'
}
$archive = [IO.Compression.ZipFile]::OpenRead($package)
try {
    foreach ($key in $items.Keys) {
        [IO.Compression.ZipFileExtensions]::ExtractToFile(
            $archive.GetEntry($key), (Join-Path $destination $items[$key]), $true)
    }
} finally {
    $archive.Dispose()
}

$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
$exe = Join-Path $destination 'TradeTerminal.exe'
$arguments = @(
    '/nologo', '/target:winexe', '/platform:x64', '/optimize+', '/codepage:65001',
    "/win32manifest:$PSScriptRoot\app.manifest", "/win32icon:$PSScriptRoot\terminal.ico",
    "/out:$exe", '/r:System.Net.Http.dll', "/r:$destination\Microsoft.Web.WebView2.Core.dll",
    "/r:$destination\Microsoft.Web.WebView2.WinForms.dll", "$PSScriptRoot\Program.cs"
)
& $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw "Windows build failed ($LASTEXITCODE)." }
Get-Item -LiteralPath $exe
