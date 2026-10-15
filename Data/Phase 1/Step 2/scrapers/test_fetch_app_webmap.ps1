[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

$appids = @{
    "EC" = "f70641f66bd443f790df4a8d80ba266a"
    "P_Olsen" = "11f5a7da064c4c259cf9bc5639a56424"
    "K_AmmAcet" = "5fc0cfec2ae3460e9cf9e100081bbabc"
    "K_CaCl2" = "a595aefbbb5042d8abb31531eb8ee969"
    "Mg" = "723505a1807f425184b3d1bdbcf3156f"
    "Zn" = "a42d7aec27984dcabe24a51992cb135e"
}

$wc = New-Object System.Net.WebClient
$wc.Headers.Add("User-Agent", "Mozilla/5.0")

foreach ($param in $appids.Keys) {
    $appid = $appids[$param]
    $url = "https://www.arcgis.com/sharing/rest/content/items/$appid/data?f=json"
    try {
        $json = $wc.DownloadString($url)
        $parsed = $json | ConvertFrom-Json
        $webmapId = $parsed.values.webmap
        Write-Host "$param : appid=$appid -> webmap=$webmapId"
    } catch {
        Write-Host "$param failed: $_"
    }
}
