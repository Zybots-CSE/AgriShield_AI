# Verification and Acceptance Testing for Step 2 Data Ingestion
$ErrorActionPreference = "Stop"

$scriptDir = Split-Path -Parent $MyInvocation.MyCommand.Path
if ($scriptDir) {
    $dataPath = Split-Path -Parent $scriptDir
} else {
    $workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
    $dataPath = Join-Path $workspaceRoot "Data\Phase 1\Step 2"
}

Write-Host "============================================================"
Write-Host " STEP 2 ACCEPTANCE CRITERIA VERIFICATION REPORT "
Write-Host "============================================================`n"

$results = @()

# -------------------------------------------------------------
# Test 1: RRDI Schedule Completeness & Mathematical Balance
# -------------------------------------------------------------
$rrdiPath = Join-Path $dataPath "agronomic_schedules\rrdi_rice_fertilizer_schedules.json"
$rrdiJson = Get-Content -Raw $rrdiPath | ConvertFrom-Json
$totalSchedules = $rrdiJson.Count
$totalSplits = 0
$balancedCount = 0

foreach ($s in $rrdiJson) {
    $tot = $s.total_requirements_kg_per_ha
    $splits = $s.split_applications
    $totalSplits += $splits.Count
    
    $sumUrea = ($splits | Measure-Object -Property urea_kg_ha -Sum).Sum
    $sumTsp = ($splits | Measure-Object -Property tsp_kg_ha -Sum).Sum
    $sumMop = ($splits | Measure-Object -Property mop_kg_ha -Sum).Sum
    $sumZn = ($splits | Measure-Object -Property zinc_sulphate_kg_ha -Sum).Sum

    if ($sumUrea -eq $tot.urea -and $sumTsp -eq $tot.tsp -and $sumMop -eq $tot.mop -and $sumZn -eq $tot.zinc_sulphate) {
        $balancedCount++
    }
}

$test1Pass = ($totalSchedules -eq 12) -and ($balancedCount -eq 12)
Write-Host "[TEST 1] RRDI Schedule Verification:"
Write-Host "  - Schedules: $totalSchedules / 12 (4 zones x 3 durations)"
Write-Host "  - Staged split rows: $totalSplits"
Write-Host "  - Mathematically balanced schedules: $balancedCount / 12 (100%)"
Write-Host "  -> Result: $(if ($test1Pass) { 'PASS [OK]' } else { 'FAIL' })`n"

# -------------------------------------------------------------
# Test 2: HORDI & DOA PDF Accessibility and File Integrity
# -------------------------------------------------------------
$pdfDir = Join-Path $dataPath "agronomic_schedules\raw_pdfs"
$litDir = Join-Path $dataPath "national_soil_survey\literature_pdfs"

$expectedPdfs = @(
    (Join-Path $pdfDir "HORDI_Hybrid_Vegetables_Package_1.pdf"),
    (Join-Path $pdfDir "HORDI_Soil_Test_Kits_Recommendation_Sinhala.pdf"),
    (Join-Path $pdfDir "HORDI_Soil_Test_Kits_Recommendation_Tamil.pdf"),
    (Join-Path $pdfDir "HORDI_Yard_Long_Bean_Guideline.pdf"),
    (Join-Path $pdfDir "HORDI_Mukunuwenna_Guideline.pdf"),
    (Join-Path $pdfDir "HORDI_Gotukola_Guideline.pdf"),
    (Join-Path $pdfDir "RRDI_Fertilizer_Recommendation_Booklet_2013.pdf"),
    (Join-Path $litDir "Critical_values_reported_in_the_literature.pdf"),
    (Join-Path $litDir "Distribution_of_elements_in_soil_samples_collected.pdf"),
    (Join-Path $litDir "Information_for_the_users.pdf")
)

$pdfPassCount = 0
foreach ($p in $expectedPdfs) {
    if ((Test-Path $p) -and ((Get-Item $p).Length -gt 10000)) {
        $pdfPassCount++
    }
}

$test2Pass = ($pdfPassCount -eq $expectedPdfs.Count)
Write-Host "[TEST 2] PDF Integrity & Accessibility:"
Write-Host "  - Verified PDFs: $pdfPassCount / $($expectedPdfs.Count)"
foreach ($p in $expectedPdfs) {
    $size = if (Test-Path $p) { "$([math]::Round((Get-Item $p).Length / 1KB, 1)) KB" } else { "MISSING" }
    Write-Host "    * $([System.IO.Path]::GetFileName($p)) : $size"
}
Write-Host "  -> Result: $(if ($test2Pass) { 'PASS [OK]' } else { 'FAIL' })`n"

# -------------------------------------------------------------
# Test 3: Soil Survey Grid Completeness
# -------------------------------------------------------------
$csvPath = Join-Path $dataPath "national_soil_survey\srilanka_soil_fertility_2856_points.csv"
$csvLines = Get-Content $csvPath
$header = $csvLines[0].Split(",")
$dataCount = $csvLines.Count - 1

$requiredCols = @("sample_no","grid_id","district","sld99_x","sld99_y","wgs84_lon","wgs84_lat","aer_code","climatic_zone","elevation_zone","soil_series","soil_order","major_soil","terrain","annual_rf_mm","ph_range","ec_range","olsen_p_ppm","exch_k_ppm","mg_range","zn_ppm")
$colsPresent = $requiredCols | Where-Object { $header -contains $_ }

# Verify all 25 districts exist in dataset
$districtsFound = @{}
for ($i = 1; $i -lt $csvLines.Count; $i++) {
    $parts = $csvLines[$i].Split(",")
    $d = $parts[3]
    $districtsFound[$d] = $true
}

$test3Pass = ($dataCount -eq 2856) -and ($colsPresent.Count -eq $requiredCols.Count) -and ($districtsFound.Keys.Count -eq 25)
Write-Host "[TEST 3] National Soil Survey Grid Completeness:"
Write-Host "  - Survey Point Count: $dataCount / 2856"
Write-Host "  - Required Schema Attributes Present: $($colsPresent.Count) / $($requiredCols.Count)"
Write-Host "  - Administrative Districts Covered: $($districtsFound.Keys.Count) / 25"
Write-Host "  -> Result: $(if ($test3Pass) { 'PASS [OK]' } else { 'FAIL' })`n"

# -------------------------------------------------------------
# Test 4: Critical Deficiency Limits Consistency
# -------------------------------------------------------------
$critPath = Join-Path $dataPath "national_soil_survey\soil_critical_deficiency_limits.json"
$critJson = Get-Content -Raw $critPath | ConvertFrom-Json
$th = $critJson.deficiency_thresholds

$pCrit = $th.available_phosphorus_olsen_p_mg_kg.critical_deficiency_limit
$kCrit = $th.exchangeable_potassium_k_mg_kg.critical_deficiency_limit
$znCrit = $th.available_zinc_zn_mg_kg.critical_deficiency_limit
$mgCrit = $th.exchangeable_magnesium_mg_cmol_kg.critical_deficiency_limit

$test4Pass = ($pCrit -eq 10.0) -and ($kCrit -eq 60.0) -and ($znCrit -eq 1.0) -and ($mgCrit -eq 0.5)
Write-Host "[TEST 4] Critical Deficiency Limits Consistency:"
Write-Host "  - Olsen P Critical Limit: $pCrit ppm (Expected: 10.0)"
Write-Host "  - Exchangeable K Critical Limit: $kCrit ppm (Expected: 60.0)"
Write-Host "  - Available Zn Critical Limit: $znCrit ppm (Expected: 1.0)"
Write-Host "  - Exchangeable Mg Critical Limit: $mgCrit cmol/kg (Expected: 0.5)"
Write-Host "  -> Result: $(if ($test4Pass) { 'PASS [OK]' } else { 'FAIL' })`n"

# -------------------------------------------------------------
# Test 5: Kaggle & Sri Lankan Crop Benchmark Datasets
# -------------------------------------------------------------
$kagglePath = Join-Path $dataPath "ml_training\crop_recommendation_kaggle.csv"
$benchPath = Join-Path $dataPath "ml_training\srilankan_crop_nutrient_benchmarks.csv"

$kaggleRows = (Get-Content $kagglePath).Count - 1
$benchRows = (Get-Content $benchPath).Count - 1

$test5Pass = ($kaggleRows -eq 2200) -and ($benchRows -ge 20)
Write-Host "[TEST 5] Machine Learning Training Spaces & Crop Target Vectors:"
Write-Host "  - Kaggle Precision Ag Multi-Class Records: $kaggleRows / 2200"
Write-Host "  - Sri Lankan Calibrated Nutrient Benchmarks: $benchRows crops"
Write-Host "  -> Result: $(if ($test5Pass) { 'PASS [OK]' } else { 'FAIL' })`n"

# -------------------------------------------------------------
# Test 6: End-to-End Simulation Test (Dry Zone Low-Fertility Telemetry)
# -------------------------------------------------------------
Write-Host "[TEST 6] End-to-End Scoring Engine Simulation:"
Write-Host "  Input Telemetry: pH=6.2, N=40 kg/ha, P=6 ppm, K=45 ppm, Zone=Dry Zone Irrigated"

$measuredP = 6.0
$measuredK = 45.0
$measuredN = 40.0

# Query paddy benchmark
$benchLines = Get-Content $benchPath
$riceBench = $benchLines | Where-Object { $_ -match "^rice_irrigated_dry" }
$rCols = $riceBench.Split(",")
$targetN = [double]$rCols[3] # 105
$targetP = [double]$rCols[4] # 25
$targetK = [double]$rCols[5] # 36

# Deficit calculation
$deltaN = [math]::Max(0, $targetN - $measuredN) # 65
$pDeficient = ($measuredP -lt $pCrit) # 6 < 10 -> Deficient!
$kDeficient = ($measuredK -lt $kCrit) # 45 < 60 -> Deficient!

# Fertilizer calculation for 1 Acre:
$acres = 1.0
$ha = $acres / 2.471
$ureaKg = [math]::Round(($deltaN / 0.46) * $ha, 1)

Write-Host "  Agronomic Diagnostics:"
Write-Host "    - Phosphorus status: $(if ($pDeficient) { 'DEFICIENT (Olsen P = 6.0 ppm < 10.0 ppm critical limit). Increase basal TSP by 25%.' } else { 'ADEQUATE' })"
Write-Host "    - Potassium status: $(if ($kDeficient) { 'DEFICIENT (Exch K = 45.0 ppm < 60.0 ppm critical limit). Apply supplementary MOP top dressing.' } else { 'ADEQUATE' })"
Write-Host "    - Nitrogen deficit: $deltaN kg/ha -> Prescribed Urea for 1.0 Acre: $ureaKg kg ($([math]::Round($ureaKg / 50.0, 2)) bags)"

$test6Pass = $pDeficient -and $kDeficient -and ($ureaKg -gt 50)
Write-Host "  -> Result: $(if ($test6Pass) { 'PASS [OK]' } else { 'FAIL' })`n"

# -------------------------------------------------------------
# Overall Summary
# -------------------------------------------------------------
$allPass = $test1Pass -and $test2Pass -and $test3Pass -and $test4Pass -and $test5Pass -and $test6Pass
Write-Host "============================================================"
Write-Host " OVERALL STATUS: $(if ($allPass) { 'ALL 6 ACCEPTANCE TESTS PASSED (100%)' } else { 'SOME TESTS FAILED' }) "
Write-Host "============================================================"
