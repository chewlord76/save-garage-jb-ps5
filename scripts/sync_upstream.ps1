param(
    [string]$Tag = "",
    [switch]$Apply
)

$ErrorActionPreference = "Stop"

if (-not (git remote | Select-String -Quiet "^upstream$")) {
    git remote add upstream https://github.com/NotHGM/save-garage.git
}

Write-Host "Fetching latest tags from upstream (NotHGM/save-garage)..." -ForegroundColor Cyan
git fetch upstream --tags

if (-not $Tag) {
    $Tag = (git tag -l "v*" --sort=-v:refname --merged upstream/main | Select-Object -First 1)
}
if (-not $Tag) {
    throw "Could not determine latest upstream tag."
}

$curVer = (Select-String -Path "engine/app.py" -Pattern "VERSION = '([^']+)'").Matches[0].Groups[1].Value
Write-Host "Current fork base version: v$curVer" -ForegroundColor Yellow
Write-Host "Target upstream tag:       $Tag" -ForegroundColor Green

$mb = (git merge-base HEAD $Tag)
$count = (git rev-list --count "$mb..$Tag")
Write-Host "New upstream commits since merge-base ($mb): $count"
if ([int]$count -eq 0) {
    Write-Host "Already up to date with $Tag." -ForegroundColor Green
    exit 0
}

Write-Host "`nRecent upstream commits:" -ForegroundColor Cyan
git log --oneline "$mb..$Tag" | Select-Object -First 30

if (-not $Apply) {
    Write-Host "`nRun with -Apply to merge $Tag on a new sync branch (keeps your 3-step JB-PS5 UI & payload untouched)." -ForegroundColor Yellow
    Write-Host "Example: .\scripts\sync_upstream.ps1 -Tag $Tag -Apply"
    exit 0
}

$branch = "sync/$Tag"
git checkout -b $branch
git merge --no-ff --no-commit $Tag
Write-Host "`nMerge started on branch '$branch'. Resolve any conflicts (usually only README.md, ui/index.html, build scripts), bump FORK_VERSION (engine/app.py), PAYLOAD_VERSION (engine/jbps5.py), and JB_PAYLOAD_VERSION (ps5-payload/src/main.c) together, tag releases as plain vX.Y.Z so old EXEs detect updates, run tests, rebuild ELF + SaveGarage.exe, and commit." -ForegroundColor Cyan
