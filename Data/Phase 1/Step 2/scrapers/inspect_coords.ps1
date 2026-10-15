$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$rawDir = Join-Path $dataPath "national_soil_survey\raw_webmaps"

Add-Type -AssemblyName System.Web.Extensions
$serializer = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength = [int]::MaxValue

function Get-LayerFeatures($filePath) {
    $raw = [System.IO.File]::ReadAllText($filePath)
    $obj = $serializer.DeserializeObject($raw)
    return $obj["operationalLayers"][0]["featureCollection"]["layers"][0]["featureSet"]["features"]
}

$ecFeatures = Get-LayerFeatures (Join-Path $rawDir "ec_431b03afc48c46868c3f854180fc8ab2.json")
$pFeatures = Get-LayerFeatures (Join-Path $rawDir "p_olsen_c106d631b5b34f9a903f7562f9b115dd.json")
$kFeatures = Get-LayerFeatures (Join-Path $rawDir "k_amm_acet_d582d3891f4c48eb9c6a80832787dfba.json")

Write-Host "EC Sample 0 geometry:" ($ecFeatures[0]["geometry"] | ConvertTo-Json -Compress)
Write-Host "EC Sample 0 attributes:" ($ecFeatures[0]["attributes"] | ConvertTo-Json -Compress)
Write-Host "P Sample 0 geometry:" ($pFeatures[0]["geometry"] | ConvertTo-Json -Compress)
Write-Host "P Sample 0 attributes:" ($pFeatures[0]["attributes"] | ConvertTo-Json -Compress)
Write-Host "K_AmmAcet Sample 0 geometry:" ($kFeatures[0]["geometry"] | ConvertTo-Json -Compress)
Write-Host "K_AmmAcet Sample 0 attributes:" ($kFeatures[0]["attributes"] | ConvertTo-Json -Compress)
