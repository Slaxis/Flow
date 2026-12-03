# Installs the Flow skills for Claude Code on this machine: each folder of skills\ becomes a junction in
# ~\.claude\skills pointing back at this repo, so an edit here is what the CLI loads. A skill of the same
# name that is a real folder (not a junction) is moved to ~\.claude\skills-backup-<date> first.
#
#   powershell -ExecutionPolicy Bypass -File install.ps1            # install or refresh
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Copy      # copy instead of linking
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Uninstall # remove the junctions this repo made
param([switch]$Copy, [switch]$Uninstall)

$ErrorActionPreference = "Stop"
$repo = Join-Path $PSScriptRoot "skills"
$target = Join-Path $env:USERPROFILE ".claude\skills"
$backup = Join-Path $env:USERPROFILE (".claude\skills-backup-" + (Get-Date -Format "yyyy-MM-dd-HHmm"))
New-Item -ItemType Directory -Force -Path $target | Out-Null

foreach ($skill in Get-ChildItem -Directory $repo) {
    $dest = Join-Path $target $skill.Name
    $item = Get-Item $dest -ErrorAction SilentlyContinue
    $isLink = $item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
    if ($Uninstall) {
        if ($isLink) { $item.Delete(); Write-Host "removed  $($skill.Name)" }
        continue
    }
    if ($isLink) { $item.Delete() }
    elseif ($item) {
        New-Item -ItemType Directory -Force -Path $backup | Out-Null
        Move-Item $dest (Join-Path $backup $skill.Name)
        Write-Host "backup   $($skill.Name) -> $backup"
    }
    if ($Copy) {
        Copy-Item -Recurse $skill.FullName $dest
        Write-Host "copied   $($skill.Name)"
    } else {
        New-Item -ItemType Junction -Path $dest -Target $skill.FullName | Out-Null
        Write-Host "linked   $($skill.Name) -> $($skill.FullName)"
    }
}
Write-Host "`nFlow $(Get-Content (Join-Path $repo 'flow\VERSION')) in $target. In Claude Code: /reload-skills, then /flow."
