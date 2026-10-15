[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$webmaps = @{
    "EC" = "431b03afc48c46868c3f854180fc8ab2"
    "P_Olsen" = "c106d631b5b34f9a903f7562f9b115dd"
    "K_AmmAcet" = "d582d3891f4c48eb9c6a80832787dfba"
    "Mg" = "a8120c776967427b8443d2c973495f03"
    "Zn" = "ca49a04038bb40d49b8d3fbd178fe40e"
}

$wc = New-Object System.Net.WebClient
$wc.Headers.Add("User-Agent", "Mozilla/5.0")

foreach ($param in $webmaps.Keys) {
    $wId = $webmaps[$param]
    $url = "https://www.arcgis.com/sharing/rest/content/items/$wId/data?f=json"
    try {
        $json = $wc.DownloadString($url)
        Write-Host "$param : downloaded $($json.Length) characters."
        $parsed = $json | ConvertFrom-Json
        $layer = $parsed.operationalLayers[0].featureCollection.layers[0]
        $fields = $layer.layerDefinition.fields | ForEach-Object { $_.name }
        $featuresCount = $layer.featureSet.features.Count
        Write-Host "  Features: $featuresCount"
        Write-Host "  Fields: $($fields -join ', ')"
        $firstAttr = $layer.featureSet.features[0].attributes
        Write-Host "  First feature attributes sample: $($firstAttr | ConvertTo-Json -Compress)"
    } catch {
        Write-Host "$param failed: $_"
    }
}
