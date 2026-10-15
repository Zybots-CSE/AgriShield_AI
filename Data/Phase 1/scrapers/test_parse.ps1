$path = "C:\Users\desan\.gemini\antigravity-ide\brain\4ae03792-1917-4e24-ad49-f321f3a58d93\.system_generated\steps\101\content.md"
$raw = [System.IO.File]::ReadAllText($path)
$idx = $raw.IndexOf("{")
$jsonStr = $raw.Substring($idx)

Write-Host "JSON length: $($jsonStr.Length)"

# Parse JSON using .NET JavaScriptSerializer or JsonDocument for performance
Add-Type -AssemblyName System.Web.Extensions
$serializer = New-Object System.Web.Script.Serialization.JavaScriptSerializer
$serializer.MaxJsonLength = [int]::MaxValue
$data = $serializer.DeserializeObject($jsonStr)

$layers = $data["operationalLayers"]
$layer0 = $layers[0]
$features = $layer0["featureCollection"]["layers"][0]["featureSet"]["features"]

Write-Host "Total extracted features: $($features.Count)"
if ($features.Count -gt 0) {
    $first = $features[0]["attributes"]
    Write-Host "Sample 1 District: $($first['District']), Sample_No: $($first['Sample_No']), PH: $($first['PH']), AER: $($first['AGRO_ECO_R'])"
}
