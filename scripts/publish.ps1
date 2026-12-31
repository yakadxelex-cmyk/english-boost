param(
    [string]$Message = ""
)

$ErrorActionPreference = "Stop"
$Root = Split-Path -Parent $PSScriptRoot
Set-Location $Root

Write-Host "[1/3] 刷新网页数据 data/packs.js ..." -ForegroundColor Cyan
python scripts/build_data.py
if ($LASTEXITCODE -ne 0) { throw "build_data.py 执行失败" }

$gitCmd = Get-Command git -ErrorAction SilentlyContinue
if ($gitCmd) {
    $git = $gitCmd.Source
} elseif (Test-Path "C:\Program Files\Git\cmd\git.exe") {
    $git = "C:\Program Files\Git\cmd\git.exe"
} else {
    Write-Host "`n[提示] 当前电脑未检测到 Git。" -ForegroundColor Yellow
    Write-Host "请先运行以下命令安装 Git（安装后重开终端）："
    Write-Host "  winget install -e --id Git.Git" -ForegroundColor Green
    exit 1
}

if (-not (Test-Path ".git")) {
    Write-Host "`n[提示] 当前目录尚未关联 GitHub 仓库。" -ForegroundColor Yellow
    Write-Host "请先在 GitHub 新建一个公开仓库（如 english-boost），然后依次运行："
    Write-Host "  git init -b main"
    Write-Host "  git remote add origin https://github.com/<你的用户名>/english-boost.git"
    Write-Host "  .\scripts\publish.ps1"
    exit 1
}

Write-Host "[2/3] 提交本地变更 ..." -ForegroundColor Cyan
& $git add .
$status = & $git status --porcelain
if (-not $status) {
    Write-Host "没有新变更需要提交。" -ForegroundColor Green
    exit 0
}

if (-not $Message) {
    $Message = "Update English Boost packs & notes ($(Get-Date -Format 'yyyy-MM-dd HH:mm'))"
}
& $git commit -m $Message

Write-Host "[3/3] 推送到 GitHub Pages ..." -ForegroundColor Cyan
$proxyEnable = (Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' -ErrorAction SilentlyContinue).ProxyEnable
$proxyServer = (Get-ItemProperty -Path 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Internet Settings' -ErrorAction SilentlyContinue).ProxyServer
if ($proxyEnable -eq 1 -and $proxyServer) {
    $pUrl = if ($proxyServer -match '^https?://') { $proxyServer } else { "http://$proxyServer" }
    & $git -c "http.proxy=$pUrl" -c "https.proxy=$pUrl" push -u origin main
} else {
    & $git push -u origin main
}
if ($LASTEXITCODE -ne 0) {
    throw "git push 失败（请检查网络连接或切换代理节点后重试）。"
}
Write-Host "`n推送完成！约 15–30 秒后在手机刷新 GitHub Pages 网址即可看到最新内容。" -ForegroundColor Green
