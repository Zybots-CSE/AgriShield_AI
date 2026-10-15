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
$kFeatures = Get-LayerFeatures (Join-Path $rawDir "k_amm_acet_d582d3891f4c48eb9c6a80832787dfba.json")
$kCacl2Features = Get-LayerFeatures (Join-Path $rawDir "k_cacl2_e602459088d74c4b9a2eac3c2bd139d2.json")
$mgFeatures = Get-LayerFeatures (Join-Path $rawDir "mg_a8120c776967427b8443d2c973495f03.json")
$znFeatures = Get-LayerFeatures (Join-Path $rawDir "zn_ca49a04038bb40d49b8d3fbd178fe40e.json")

Write-Host "Feature counts:"
Write-Host "  pH: $($phFeatures.Count)"
Write-Host "  EC: $($ecFeatures.Count)"
Write-Host "  P: $($pFeatures.Count)"
Write-Host "  K (AmmAcet): $($kFeatures.Count)"
Write-Host "  K (CaCl2): $($kCacl2Features.Count)"
Write-Host "  Mg: $($mgFeatures.Count)"
Write-Host "  Zn: $($znFeatures.Count)"

$ecMap = @{}
foreach ($f in $ecFeatures) {
    $k = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    $ecMap[$k] = $f['attributes']['EC']
}

$pMap = @{}
foreach ($f in $pFeatures) {
    $k = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    $pVal = if ($f['attributes']['P']) { $f['attributes']['P'] } else { $f['attributes']['_'] }
    $pMap[$k] = $pVal
}

$kMap = @{}
foreach ($f in $kFeatures) {
    $k = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    $kVal = if ($f['attributes']['K']) { $f['attributes']['K'] } else { $f['attributes']['_'] }
    $kMap[$k] = $kVal
}

$kCaCl2Map = @{}
foreach ($f in $kCacl2Features) {
    $k = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    $kVal = if ($f['attributes']['K']) { $f['attributes']['K'] } else { $f['attributes']['_'] }
    $kCaCl2Map[$k] = $kVal
}

$mgMap = @{}
foreach ($f in $mgFeatures) {
    $k = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    $mgMap[$k] = $f['attributes']['Mg']
}

$znMap = @{}
foreach ($f in $znFeatures) {
    $k = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    $znMap[$k] = $f['attributes']['Zn']
}

$ecMatches = 0; $pMatches = 0; $kMatches = 0; $kCaCl2Matches = 0; $mgMatches = 0; $znMatches = 0

foreach ($f in $phFeatures) {
    $coord = "$([int]$f['attributes']['X'])_$([int]$f['attributes']['Y'])"
    if ($ecMap.ContainsKey($coord)) { $ecMatches++ }
    if ($pMap.ContainsKey($coord)) { $pMatches++ }
    if ($kMap.ContainsKey($coord)) { $kMatches++ }
    if ($kCaCl2Map.ContainsKey($coord)) { $kCaCl2Matches++ }
    if ($mgMap.ContainsKey($coord)) { $mgMatches++ }
    if ($znMap.ContainsKey($coord)) { $znMatches++ }
}

Write-Host "`nJoin matches against $($phFeatures.Count) pH points:"
Write-Host "  EC matches: $ecMatches ($([math]::Round($ecMatches * 100 / $phFeatures.Count, 1))%)"
Write-Host "  P matches: $pMatches ($([math]::Round($pMatches * 100 / $phFeatures.Count, 1))%)"
Write-Host "  K (AmmAcet) matches: $kMatches ($([math]::Round($kMatches * 100 / $phFeatures.Count, 1))%)"
Write-Host "  K (CaCl2) matches: $kCaCl2Matches ($([math]::Round($kCaCl2Matches * 100 / $phFeatures.Count, 1))%)"
Write-Host "  Mg matches: $mgMatches ($([math]::Round($mgMatches * 100 / $phFeatures.Count, 1))%)"
Write-Host "  Zn matches: $znMatches ($([math]::Round($znMatches * 100 / $phFeatures.Count, 1))%)"
