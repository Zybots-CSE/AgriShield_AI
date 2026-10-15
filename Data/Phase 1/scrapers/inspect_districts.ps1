$path = "C:\Users\desan\.gemini\antigravity-ide\brain\4ae03792-1917-4e24-ad49-f321f3a58d93\.system_generated\steps\101\content.md"
$raw = [System.IO.File]::ReadAllText($path)
$idx = $raw.IndexOf("{")
$jsonStr = $raw.Substring($idx)

Add-Type -AssemblyName System.Web.Extensions
$serializer = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength = [int]::MaxValue
$data = $serializer.DeserializeObject($jsonStr)

$features = $data["operationalLayers"][0]["featureCollection"]["layers"][0]["featureSet"]["features"]

$districts = @{}
$phVals = @{}
foreach ($f in $features) {
    $a = $f["attributes"]
    $d = $a["District"]
    $p = $a["PH"]
    if (-not $districts.ContainsKey($d)) { $districts[$d] = 0 }
    $districts[$d]++
    if (-not $phVals.ContainsKey($p)) { $phVals[$p] = 0 }
    $phVals[$p]++
}

Write-Host "Unique Districts count: $($districts.Count)"
foreach ($k in ($districts.Keys | Sort-Object)) {
    Write-Host "$k : $($districts[$k])"
}

Write-Host "`nPH value distribution:"
foreach ($k in ($phVals.Keys | Sort-Object)) {
    Write-Host "$k : $($phVals[$k])"
}
