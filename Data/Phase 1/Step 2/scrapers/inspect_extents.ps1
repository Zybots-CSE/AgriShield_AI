$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$rawDir = Join-Path $dataPath "national_soil_survey\raw_webmaps"

Add-Type -AssemblyName System.Web.Extensions
$serializer = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength = [int]::MaxValue

function Inspect-Layer($name, $file) {
    $raw = [System.IO.File]::ReadAllText((Join-Path $rawDir $file))
    $obj = $serializer.DeserializeObject($raw)
    $layer = $obj["operationalLayers"][0]["featureCollection"]["layers"][0]
    $features = $layer["featureSet"]["features"]
    
    $minX = [double]::MaxValue; $maxX = [double]::MinValue
    $minY = [double]::MaxValue; $maxY = [double]::MinValue
    foreach ($f in $features) {
        $gx = [double]$f["geometry"]["x"]
        $gy = [double]$f["geometry"]["y"]
        if ($gx -lt $minX) { $minX = $gx }
        if ($gx -gt $maxX) { $maxX = $gx }
        if ($gy -lt $minY) { $minY = $gy }
        if ($gy -gt $maxY) { $maxY = $gy }
    }
    
    Write-Host "$name ($($features.Count) points):"
    Write-Host "  Extent WebMercator: X[$minX, $maxX], Y[$minY, $maxY]"
    # Sample 3 values
    $vals = $features | Select-Object -First 5 | ForEach-Object {
        $a = $_["attributes"]
        $prop = $a.Keys | Where-Object { $_ -notin @("FID","FID_12","X","Y","Sample_No","Grid_ID","MU_ID_1","OR_ID","SerID","FINAL_ID","GreGrpID","SubGrpID","SubOrdID","SeCo") }
        "$($prop -join '/'): $(($prop | ForEach-Object { $a[$_] }) -join '/')"
    }
    Write-Host "  Sample attributes: $($vals[0])"
}

Inspect-Layer "pH" "ph_968669c100fc481598c48a9163b67f05.json"
Inspect-Layer "EC" "ec_431b03afc48c46868c3f854180fc8ab2.json"
Inspect-Layer "P_Olsen" "p_olsen_c106d631b5b34f9a903f7562f9b115dd.json"
Inspect-Layer "K_AmmAcet" "k_amm_acet_d582d3891f4c48eb9c6a80832787dfba.json"
Inspect-Layer "K_CaCl2" "k_cacl2_e602459088d74c4b9a2eac3c2bd139d2.json"
Inspect-Layer "Mg" "mg_a8120c776967427b8443d2c973495f03.json"
Inspect-Layer "Zn" "zn_ca49a04038bb40d49b8d3fbd178fe40e.json"
