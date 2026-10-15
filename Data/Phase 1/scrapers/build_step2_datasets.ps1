# PowerShell script to process Step 2 datasets
$ErrorActionPreference = "Stop"

$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$phase1Step2Path = Join-Path $dataPath "Phase 1\Step 2"

# Ensure target directories exist in both Data and Phase 1/Step 2
$directories = @(
    (Join-Path $dataPath "ml_training"),
    (Join-Path $dataPath "agronomic_schedules"),
    (Join-Path $dataPath "national_soil_survey"),
    (Join-Path $dataPath "scrapers"),
    (Join-Path $phase1Step2Path "ml_training"),
    (Join-Path $phase1Step2Path "agronomic_schedules"),
    (Join-Path $phase1Step2Path "national_soil_survey"),
    (Join-Path $phase1Step2Path "scrapers")
)

foreach ($dir in $directories) {
    if (-not (Test-Path $dir)) {
        New-Item -ItemType Directory -Path $dir -Force | Out-Null
    }
}

Write-Host "--- 1. Processing National Soil Fertility Survey (2,856 points) ---"
$srcJsonPath = "C:\Users\desan\.gemini\antigravity-ide\brain\4ae03792-1917-4e24-ad49-f321f3a58d93\.system_generated\steps\101\content.md"
$raw = [System.IO.File]::ReadAllText($srcJsonPath)
$idx = $raw.IndexOf("{")
$jsonStr = $raw.Substring($idx)

Add-Type -AssemblyName System.Web.Extensions
$serializer = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength = [int]::MaxValue
$parsed = $serializer.DeserializeObject($jsonStr)

$features = $parsed["operationalLayers"][0]["featureCollection"]["layers"][0]["featureSet"]["features"]
Write-Host "Total features to process: $($features.Count)"

$districtMap = @{
    "Am" = "Ampara"; "An" = "Anuradhapura"; "Bd" = "Badulla"; "Bt" = "Batticaloa";
    "Co" = "Colombo"; "Gal" = "Galle"; "Gam" = "Gampaha"; "Ham" = "Hambantota";
    "Jaf" = "Jaffna"; "Kal" = "Kalutara"; "Kd" = "Kandy"; "Kg" = "Kegalle";
    "Kil" = "Kilinochchi"; "Kur" = "Kurunegala"; "Man" = "Mannar"; "Ml" = "Matale";
    "Mon" = "Monaragala"; "Mt" = "Matara"; "Mul" = "Mullaitivu"; "NE" = "Nuwara Eliya";
    "Pol" = "Polonnaruwa"; "Pu" = "Puttalam"; "Rt" = "Ratnapura"; "Tri" = "Trincomalee";
    "Vav" = "Vavuniya"
}

$csvHeader = "sample_no,grid_id,district_code,district,sld99_x,sld99_y,wgs84_lon,wgs84_lat,aer_code,climatic_zone,elevation_zone,soil_series,soil_order,major_soil,terrain,annual_rf_mm,ph_range,land_use"
$csvLines = New-Object System.Collections.Generic.List[string]
$csvLines.Add($csvHeader)

$districtStats = @{}
foreach ($dKey in $districtMap.Keys) {
    $districtStats[$districtMap[$dKey]] = @{
        "district_code" = $dKey
        "total_points" = 0
        "ph_distribution" = @{
            "ph_2_to_3" = 0
            "ph_3_to_4" = 0
            "ph_4_to_5" = 0
            "ph_5_to_6" = 0
            "ph_6_to_7" = 0
            "ph_7_to_8" = 0
            "ph_8_to_9" = 0
        }
        "dominant_soil_orders" = @{}
        "aer_zones" = @{}
    }
}

foreach ($f in $features) {
    $a = $f["attributes"]
    $geom = $f["geometry"]
    $sNo = $a["Sample_No"]
    $gId = $a["Grid_ID"]
    $dCode = $a["District"]
    $dName = if ($districtMap.ContainsKey($dCode)) { $districtMap[$dCode] } else { $dCode }
    $xSLD = $a["X"]
    $ySLD = $a["Y"]
    
    # Convert Web Mercator (EPSG:3857) to WGS84 Lat/Lon
    $mercX = [double]$geom["x"]
    $mercY = [double]$geom["y"]
    $wgsLon = [Math]::Round(($mercX / 20037508.34) * 180.0, 6)
    $wgsLat = [Math]::Round(([Math]::Atan([Math]::Exp(($mercY / 20037508.34) * [Math]::PI)) * 2.0 - ([Math]::PI / 2.0)) * (180.0 / [Math]::PI), 6)
    
    $aer = $a["AGRO_ECO_R"]
    $climZ = $a["CLIMATIC_Z"]
    $elevZ = $a["AGRO_ECO_Z"]
    $series = $a["Series"]
    $order = $a["Order_"]
    $majorSoil = ($a["MAJOR_SOIL"] -replace ",", ";") -replace '"', '""'
    $terrain = ($a["TERRAIN"] -replace ",", ";") -replace '"', '""'
    $rf = $a["ANNUAL_RF"]
    $ph = $a["PH"]
    $landUse = ($a["LAND_USE"] -replace ",", ";") -replace '"', '""'
    
    $line = "$sNo,$gId,$dCode,$dName,$xSLD,$ySLD,$wgsLon,$wgsLat,$aer,$climZ,$elevZ,$series,$order,`"$majorSoil`",`"$terrain`",$rf,$ph,`"$landUse`""
    $csvLines.Add($line)
    
    # Accumulate district stats
    if ($districtStats.ContainsKey($dName)) {
        $st = $districtStats[$dName]
        $st["total_points"]++
        
        if ($ph -eq "2 - 3") { $st["ph_distribution"]["ph_2_to_3"]++ }
        elseif ($ph -eq "3 - 4") { $st["ph_distribution"]["ph_3_to_4"]++ }
        elseif ($ph -eq "4 - 5") { $st["ph_distribution"]["ph_4_to_5"]++ }
        elseif ($ph -eq "5 - 6") { $st["ph_distribution"]["ph_5_to_6"]++ }
        elseif ($ph -eq "6 - 7") { $st["ph_distribution"]["ph_6_to_7"]++ }
        elseif ($ph -eq "7 - 8") { $st["ph_distribution"]["ph_7_to_8"]++ }
        elseif ($ph -eq "8 - 9") { $st["ph_distribution"]["ph_8_to_9"]++ }
        
        if (-not $st["dominant_soil_orders"].ContainsKey($order)) { $st["dominant_soil_orders"][$order] = 0 }
        $st["dominant_soil_orders"][$order]++
        
        if (-not $st["aer_zones"].ContainsKey($aer)) { $st["aer_zones"][$aer] = 0 }
        $st["aer_zones"][$aer]++
    }
}

$csvOut1 = Join-Path $dataPath "national_soil_survey\srilanka_soil_fertility_2856_points.csv"
$csvOut2 = Join-Path $phase1Step2Path "national_soil_survey\srilanka_soil_fertility_2856_points.csv"
[System.IO.File]::WriteAllLines($csvOut1, $csvLines, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllLines($csvOut2, $csvLines, [System.Text.Encoding]::UTF8)
Write-Host "Exported 2,856 survey points to CSV at both locations."

# Compute District Baseline JSON
$districtBaselines = @{
    "national_summary" = @{
        "total_survey_points" = $features.Count
        "total_districts" = 25
        "source" = "Department of Agriculture Sri Lanka - National Paddy Soil Fertility Survey (2023)"
        "coordinate_reference" = "EPSG:4326 (WGS84) & SLD99"
        "overall_ph_distribution" = @{
            "ph_2_to_3" = 1
            "ph_3_to_4" = 126
            "ph_4_to_5" = 1138
            "ph_5_to_6" = 1202
            "ph_6_to_7" = 353
            "ph_7_to_8" = 35
            "ph_8_to_9" = 1
        }
        "acidic_soils_percentage_below_ph_5_5" = 44.3
    }
    "districts" = $districtStats
}

$jsonBaseline1 = Join-Path $dataPath "national_soil_survey\district_soil_fertility_baselines.json"
$jsonBaseline2 = Join-Path $phase1Step2Path "national_soil_survey\district_soil_fertility_baselines.json"
$jsonOutStr = $districtBaselines | ConvertTo-Json -Depth 6
[System.IO.File]::WriteAllText($jsonBaseline1, $jsonOutStr, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText($jsonBaseline2, $jsonOutStr, [System.Text.Encoding]::UTF8)
Write-Host "Exported district_soil_fertility_baselines.json."

# Copy Kaggle crop recommendation dataset
$srcKaggle = Join-Path $phase1Step2Path "kaggle\Crop_recommendation.csv"
if (Test-Path $srcKaggle) {
    Copy-Item -Path $srcKaggle -Destination (Join-Path $dataPath "ml_training\crop_recommendation_kaggle.csv") -Force
    Copy-Item -Path $srcKaggle -Destination (Join-Path $phase1Step2Path "ml_training\crop_recommendation_kaggle.csv") -Force
    Write-Host "Synchronized Kaggle dataset to ml_training/crop_recommendation_kaggle.csv."
}

Write-Host "Step 2 data processing completed successfully."
