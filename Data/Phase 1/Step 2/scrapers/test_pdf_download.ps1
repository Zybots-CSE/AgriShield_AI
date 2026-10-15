[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$targetDir = "d:\University Academics\Semester 2.5\AgriTech - Zybots\Data\agronomic_schedules\raw_pdfs"
if (-not (Test-Path $targetDir)) { New-Item -ItemType Directory -Path $targetDir -Force | Out-Null }

$literatureDir = "d:\University Academics\Semester 2.5\AgriTech - Zybots\Data\national_soil_survey\literature_pdfs"
if (-not (Test-Path $literatureDir)) { New-Item -ItemType Directory -Path $literatureDir -Force | Out-Null }

$wc = New-Object System.Net.WebClient
$wc.Headers.Add("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64)")

# Test DOA direct PDF
$doaUrl = "https://doa.gov.lk/wp-content/uploads/2023/02/Critical-values-reported-in-the-literature-1.pdf"
$doaDest = Join-Path $literatureDir "Critical_values_reported_in_the_literature.pdf"
try {
    Write-Host "Downloading DOA PDF: $doaUrl"
    $wc.DownloadFile($doaUrl, $doaDest)
    $fi = Get-Item $doaDest
    Write-Host "Success! Saved $doaDest ($($fi.Length) bytes)"
} catch {
    Write-Host "Failed to download DOA PDF: $_"
}

# Test Google Drive download
$driveId = "17rfZmdCNI_uZ7dL6WT8MzjhYOoAEmyL2" # Soil test kit Sinhala
$driveUrl = "https://drive.google.com/uc?export=download&id=$driveId"
$driveDest = Join-Path $targetDir "HORDI_Soil_Test_Kits_Recommendation_Sinhala.pdf"
try {
    Write-Host "Downloading Google Drive PDF: $driveUrl"
    $wc.DownloadFile($driveUrl, $driveDest)
    $fi = Get-Item $driveDest
    Write-Host "Success! Saved $driveDest ($($fi.Length) bytes)"
} catch {
    Write-Host "Failed to download Drive PDF: $_"
}
