# Synchronize all Data contents to Data/Phase 1/Step 2
$ErrorActionPreference = "Stop"

$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$step2Path = Join-Path $dataPath "Phase 1\Step 2"

$folders = @("agronomic_schedules", "ml_training", "national_soil_survey", "scrapers")

foreach ($f in $folders) {
    $src = Join-Path $dataPath $f
    $dst = Join-Path $step2Path $f
    if (-not (Test-Path $dst)) { New-Item -ItemType Directory -Path $dst -Force | Out-Null }

    Get-ChildItem -Path $src -Recurse | ForEach-Object {
        $relPath = $_.FullName.Substring($src.Length + 1)
        $targetFile = Join-Path $dst $relPath
        if ($_.PSIsContainer) {
            if (-not (Test-Path $targetFile)) { New-Item -ItemType Directory -Path $targetFile -Force | Out-Null }
        } else {
            $targetDir = [System.IO.Path]::GetDirectoryName($targetFile)
            if (-not (Test-Path $targetDir)) { New-Item -ItemType Directory -Path $targetDir -Force | Out-Null }
            Copy-Item -Path $_.FullName -Destination $targetFile -Force
        }
    }
    Write-Host "Synchronized $f -> Phase 1/Step 2/$f"
}

Write-Host "All Step 2 directories synchronized successfully."
