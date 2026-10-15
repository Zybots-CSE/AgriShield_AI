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

$phFeatures = Get-LayerFeatures (Join-Path $rawDir "ph_968669c100fc481598c48a9163b67f05.json")
$ecFeatures = Get-LayerFeatures (Join-Path $rawDir "ec_431b03afc48c46868c3f854180fc8ab2.json")
$pFeatures = Get-LayerFeatures (Join-Path $rawDir "p_olsen_c106d631b5b34f9a903f7562f9b115dd.json")

function Get-GeoKey($f) {
    # Round Web Mercator coords to nearest 50m
    $gx = [math]::Round([double]$f["geometry"]["x"] / 50.0) * 50
    $gy = [math]::Round([double]$f["geometry"]["y"] / 50.0) * 50
    return "$gx`_$gy"
}

$ecGeoMap = @{}
foreach ($f in $ecFeatures) {
    $ecGeoMap[(Get-GeoKey $f)] = $f["attributes"]["EC"]
}

$pGeoMap = @{}
foreach ($f in $pFeatures) {
    $pVal = if ($f["attributes"]["P"]) { $f["attributes"]["P"] } else { $f["attributes"]["_"] }
    $pGeoMap[(Get-GeoKey $f)] = $pVal
}

$ecMatches = 0; $pMatches = 0
foreach ($f in $phFeatures) {
    $gk = Get-GeoKey $f
    if ($ecGeoMap.ContainsKey($gk)) { $ecMatches++ }
    if ($pGeoMap.ContainsKey($gk)) { $pMatches++ }
}

Write-Host "Geometric join matches against 2,856 pH points:"
Write-Host "  EC matches: $ecMatches ($([math]::Round($ecMatches * 100 / $phFeatures.Count, 1))%)"
Write-Host "  P matches: $pMatches ($([math]::Round($pMatches * 100 / $phFeatures.Count, 1))%)"
