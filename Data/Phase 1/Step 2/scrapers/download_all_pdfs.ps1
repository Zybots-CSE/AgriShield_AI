[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ErrorActionPreference = "Continue"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($scriptDir) {
    $phase1Step2Path = Split-Path -Parent $scriptDir
} else {
    $phase1Step2Path = "d:\University Academics\Semester 2.5\AgriTech - Zybots\Data\Phase 1\Step 2"
}

$hordiDir = Join-Path $phase1Step2Path "agronomic_schedules\raw_pdfs"
$soilLitDir = Join-Path $phase1Step2Path "national_soil_survey\literature_pdfs"

foreach ($d in @($hordiDir, $soilLitDir)) {
    if (-not (Test-Path $d)) {
        New-Item -ItemType Directory -Path $d -Force | Out-Null
    }
}

$wc = New-Object System.Net.WebClient
$wc.Headers.Add("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

$googleDriveFiles = @{
    "HORDI_Hybrid_Vegetables_Package_1.pdf" = "1I3Vwb2YCnIrdaQ2dklfCNjH0RsvK52hL"
    "HORDI_Soil_Test_Kits_Recommendation_Sinhala.pdf" = "17rfZmdCNI_uZ7dL6WT8MzjhYOoAEmyL2"
    "HORDI_Soil_Test_Kits_Recommendation_Tamil.pdf" = "1O1-OWllCP9lZqay9WoYwvDy19PX9nQdc"
    "HORDI_Yard_Long_Bean_Guideline.pdf" = "15gLf2OJSrvFM0O3WLcAZ_LjUr4TBN2G6"
    "HORDI_Mukunuwenna_Guideline.pdf" = "1o76ZoagD4xCX9nhmQWYu3TrZLFtkS-vd"
    "HORDI_Gotukola_Guideline.pdf" = "18JTgapBAekzIA1g-odcgXXMsF7pEbGr0"
    "RRDI_Fertilizer_Recommendation_Booklet_2013.pdf" = "1_3IzlrVF10Av2mlhrGlobinCuXOQDsTr"
}

Write-Host "=== 1. Downloading HORDI & RRDI Google Drive PDFs ==="
foreach ($fname in $googleDriveFiles.Keys) {
    $driveId = $googleDriveFiles[$fname]
    $dest = Join-Path $hordiDir $fname
    
    if ((Test-Path $dest) -and ((Get-Item $dest).Length -gt 10000)) {
        Write-Host "Already exists: $fname ($((Get-Item $dest).Length) bytes)"
        continue
    }

    $url = "https://drive.google.com/uc?export=download&id=$driveId"
    Write-Host "Downloading $fname from $url ..."
    try {
        $wc.DownloadFile($url, $dest)
        $size = (Get-Item $dest).Length
        Write-Host "  Success: $fname ($size bytes)"
    } catch {
        Write-Host "  Error downloading $fname : $_"
    }
}

$doaLiteratureFiles = @{
    "Critical_values_reported_in_the_literature.pdf" = "https://doa.gov.lk/wp-content/uploads/2023/02/Critical-values-reported-in-the-literature-1.pdf"
    "Distribution_of_elements_in_soil_samples_collected.pdf" = "https://doa.gov.lk/wp-content/uploads/2023/03/Distribution-of-elements-in-soil-samples-collected.pdf"
    "Information_for_the_users.pdf" = "https://doa.gov.lk/wp-content/uploads/2023/02/Information-for-the-users.pdf"
}

Write-Host "`n=== 2. Downloading DOA Soil Survey Literature PDFs ==="
foreach ($fname in $doaLiteratureFiles.Keys) {
    $url = $doaLiteratureFiles[$fname]
    $dest = Join-Path $soilLitDir $fname

    if ((Test-Path $dest) -and ((Get-Item $dest).Length -gt 1000)) {
        Write-Host "Already exists: $fname ($((Get-Item $dest).Length) bytes)"
        continue
    }

    Write-Host "Downloading $fname from $url ..."
    try {
        $wc.DownloadFile($url, $dest)
        $size = (Get-Item $dest).Length
        Write-Host "  Success: $fname ($size bytes)"
    } catch {
        Write-Host "  Error downloading $fname : $_"
    }
}

Write-Host "`nAll PDF downloads finished."
