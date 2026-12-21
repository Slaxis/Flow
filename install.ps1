# Installs the Flow skills for Claude Code on this machine: each folder of skills\ becomes a junction in
# ~\.claude\skills pointing back at this repo, so an edit here is what the CLI loads. A skill of the same
# name that is a real folder (not a junction) is moved to ~\.claude\skills-backup-<date> first.
# Linked, Flow checks for a new release once a day (skills\flow\scripts\update.py, a hook in settings.json).
#
#   irm https://raw.githubusercontent.com/Slaxis/Flow/main/install.ps1 | iex
#                     from GitHub: clones Flow into ~\.claude\flow (or brings that clone up to date) and
#                     runs the installer of the clone. FLOW_HOME names another folder.
#   powershell -ExecutionPolicy Bypass -File install.ps1            # from a folder of Flow: install or refresh
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Copy      # copy instead of linking
#   powershell -ExecutionPolicy Bypass -File install.ps1 -Uninstall # remove the junctions this folder made
param([switch]$Copy, [switch]$Uninstall)

# A block of its own: run by `iex`, what is set here must not stay in the user's terminal.
& {
    $ErrorActionPreference = "Stop"

    function Find-Python {
        $ErrorActionPreference = "Continue"
        foreach ($name in "python", "py", "python3") {
            if (Get-Command $name -CommandType Application -ErrorAction SilentlyContinue) {
                $ok = & $name -c "import sys; print(sys.version_info >= (3, 10))" 2>$null
                if ("$ok".Trim() -eq "True") { return $name }
            }
        }
    }

    if (-not $PSScriptRoot -or -not (Test-Path (Join-Path $PSScriptRoot "skills\flow\VERSION"))) {
        if ($Copy -or $Uninstall) {
            throw "-Copy and -Uninstall run from the folder of Flow: its own install.ps1 (by default, ~\.claude\flow)."
        }
        if (-not (Get-Command git -ErrorAction SilentlyContinue)) {
            throw "Flow needs git: winget install Git.Git, open a new terminal and run this again."
        }
        if (-not (Find-Python)) {
            throw "Flow needs Python 3.10 or newer: winget install Python.Python.3.13, open a new terminal and run this again."
        }
        $from = if ($env:FLOW_REPO) { $env:FLOW_REPO } else { "https://github.com/Slaxis/Flow" }
        $clone = if ($env:FLOW_HOME) { $env:FLOW_HOME } else { Join-Path $env:USERPROFILE ".claude\flow" }
        if ((Test-Path (Join-Path $clone ".git")) -and (Test-Path (Join-Path $clone "skills\flow\VERSION"))) {
            git -C $clone pull -q --ff-only
            if ($LASTEXITCODE) { throw "$clone could not be brought up to date: git says why above. Nothing else changed." }
        } elseif (Test-Path $clone) {
            throw "$clone exists and is not a clone of Flow. Move it, or name another folder in FLOW_HOME."
        } else {
            git clone -q --branch main $from $clone
            if ($LASTEXITCODE) { throw "the clone of $from failed: git says why above." }
        }
        powershell -NoProfile -ExecutionPolicy Bypass -File (Join-Path $clone "install.ps1")
        if ($LASTEXITCODE) { throw "the installer of $clone failed: its message is above." }
        return
    }

    $repo = Join-Path $PSScriptRoot "skills"
    $target = Join-Path $env:USERPROFILE ".claude\skills"
    $backup = Join-Path $env:USERPROFILE (".claude\skills-backup-" + (Get-Date -Format "yyyy-MM-dd-HHmm"))
    New-Item -ItemType Directory -Force -Path $target | Out-Null
    $python = Find-Python
    $update = Join-Path $repo "flow\scripts\update.py"

    $others = 0  # links of another folder of Flow: an uninstall leaves them, and the hook that updates that folder
    foreach ($skill in Get-ChildItem -Directory $repo) {
        $dest = Join-Path $target $skill.Name
        $item = Get-Item $dest -ErrorAction SilentlyContinue
        $isLink = $item -and ($item.Attributes -band [IO.FileAttributes]::ReparsePoint)
        if ($Uninstall) {
            if ($isLink) {
                $to = "$(@($item.Target)[0])".TrimEnd("\")
                # Its own link, or one that points nowhere (this folder was moved after it was installed).
                if ($to -ieq $skill.FullName.TrimEnd("\") -or -not $to -or -not (Test-Path -LiteralPath $to)) {
                    $item.Delete(); Write-Host "removed  $($skill.Name)"
                }
                else { $others++; Write-Host "kept     $($skill.Name) -> $to (the link of another folder)" }
            }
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
    if ($python) {
        if ($Uninstall -and $others) { Write-Host "kept     the update hook: it is of the folder those links point to" }
        elseif ($Copy -or $Uninstall) { & $python $update --remove } else { & $python $update --install }
    } elseif (-not $Uninstall) {
        Write-Host "missing  Python 3.10 or newer: Flow needs it. Install it and run this again."
    }
    if ($Uninstall) { return }
    Write-Host "`nFlow $(Get-Content (Join-Path $repo 'flow\VERSION')) in $target. In Claude Code: /reload-skills, then /flow."
}
