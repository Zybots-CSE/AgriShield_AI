$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$rawDir = Join-Path $dataPath "national_soil_survey\raw_webmaps"

Add-Type -AssemblyName System.Web.Extensions
$serializer = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength = [int]::MaxValue

function Get-LayerData($filePath) {
    $raw = [System.IO.File]::ReadAllText($filePath)
    $obj = $serializer.DeserializeObject($raw)
    return $obj["operationalLayers"][0]["featureCollection"]["layers"][0]
}

$kLayer = Get-LayerData (Join-Path $rawDir "k_cacl2_e602459088d74c4b9a2eac3c2bd139d2.json")
$kFields = $kLayer["layerDefinition"]["fields"] | ForEach-Object { $_["name"] }
Write-Host "K_CaCl2 fields: $($kFields -join ', ')"
Write-Host "K_CaCl2 features count: $($kLayer['featureSet']['features'].Count)"
$sampleK = $kLayer['featureSet']['features'][0]['attributes']
Write-Host "Sample K attributes: $($sampleK | ConvertTo-Json -Compress)"
