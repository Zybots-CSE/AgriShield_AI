[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ErrorActionPreference = "Continue"

$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$phase1Step2Path = Join-Path $dataPath "Phase 1\Step 2"

$hordiDir1 = Join-Path $dataPath "agronomic_schedules\raw_pdfs"
$hordiDir2 = Join-Path $phase1Step2Path "agronomic_schedules\raw_pdfs"
$soilLitDir1 = Join-Path $dataPath "national_soil_survey\literature_pdfs"
$soilLitDir2 = Join-Path $phase1Step2Path "national_soil_survey\literature_pdfs"

foreach ($d in @($hordiDir1, $hordiDir2, $soilLitDir1, $soilLitDir2)) {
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
    $dest1 = Join-Path $hordiDir1 $fname
    $dest2 = Join-Path $hordiDir2 $fname
    
    if ((Test-Path $dest1) -and ((Get-Item $dest1).Length -gt 10000)) {
        Write-Host "Already exists: $fname ($((Get-Item $dest1).Length) bytes)"
        if (-not (Test-Path $dest2)) { Copy-Item -Path $dest1 -Destination $dest2 -Force }
        continue
    }

    $url = "https://drive.google.com/uc?export=download&id=$driveId"
    Write-Host "Downloading $fname from $url ..."
    try {
        $wc.DownloadFile($url, $dest1)
        $size = (Get-Item $dest1).Length
        Write-Host "  Success: $fname ($size bytes)"
        Copy-Item -Path $dest1 -Destination $dest2 -Force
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
    $dest1 = Join-Path $soilLitDir1 $fname
    $dest2 = Join-Path $soilLitDir2 $fname

    if ((Test-Path $dest1) -and ((Get-Item $dest1).Length -gt 1000)) {
        Write-Host "Already exists: $fname ($((Get-Item $dest1).Length) bytes)"
        if (-not (Test-Path $dest2)) { Copy-Item -Path $dest1 -Destination $dest2 -Force }
        continue
    }

    Write-Host "Downloading $fname from $url ..."
    try {
        $wc.DownloadFile($url, $dest1)
        $size = (Get-Item $dest1).Length
        Write-Host "  Success: $fname ($size bytes)"
        Copy-Item -Path $dest1 -Destination $dest2 -Force
    } catch {
        Write-Host "  Error downloading $fname : $_"
    }
}

Write-Host "`nAll PDF downloads finished."
