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

# Compare first 5 pH points against EC points
for ($i = 0; $i -lt 5; $i++) {
    $ph = $phFeatures[$i]
    $px = [double]$ph["geometry"]["x"]
    $py = [double]$ph["geometry"]["y"]
    
    $minDist = [double]::MaxValue
    $nearestEC = $null
    foreach ($ec in $ecFeatures) {
        $ex = [double]$ec["geometry"]["x"]
        $ey = [double]$ec["geometry"]["y"]
        $d = [math]::Sqrt(($px - $ex)*($px - $ex) + ($py - $ey)*($py - $ey))
        if ($d -lt $minDist) {
            $minDist = $d
            $nearestEC = $ec
        }
    }
    Write-Host "pH point $i (Sample: $($ph['attributes']['Sample_No']), Dist: $($ph['attributes']['District'])) -> nearest EC dist: $([math]::Round($minDist, 1))m, EC val: $($nearestEC['attributes']['EC'])"
}
