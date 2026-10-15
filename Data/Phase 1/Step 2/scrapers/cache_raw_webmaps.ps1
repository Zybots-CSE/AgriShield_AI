[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12
$ErrorActionPreference = "Stop"

$workspaceRoot = "d:\University Academics\Semester 2.5\AgriTech - Zybots"
$dataPath = Join-Path $workspaceRoot "Data"
$rawDir = Join-Path $dataPath "national_soil_survey\raw_webmaps"
if (-not (Test-Path $rawDir)) { New-Item -ItemType Directory -Path $rawDir -Force | Out-Null }

$webmaps = @{
    "ph" = "968669c100fc481598c48a9163b67f05"
    "ec" = "431b03afc48c46868c3f854180fc8ab2"
    "p_olsen" = "c106d631b5b34f9a903f7562f9b115dd"
    "k_amm_acet" = "d582d3891f4c48eb9c6a80832787dfba"
    "k_cacl2" = "e602459088d74c4b9a2eac3c2bd139d2"
    "mg" = "a8120c776967427b8443d2c973495f03"
    "zn" = "ca49a04038bb40d49b8d3fbd178fe40e"
}

$wc = New-Object System.Net.WebClient
$wc.Headers.Add("User-Agent", "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36")

foreach ($name in $webmaps.Keys) {
    $wId = $webmaps[$name]
    $dest = Join-Path $rawDir "$name`_$wId.json"
    if ((Test-Path $dest) -and ((Get-Item $dest).Length -gt 100000)) {
        Write-Host "Raw webmap $name already cached: $dest ($((Get-Item $dest).Length) bytes)"
        continue
    }
    $url = "https://www.arcgis.com/sharing/rest/content/items/$wId/data?f=json"
    Write-Host "Downloading $name ($wId) from $url ..."
    $wc.DownloadFile($url, $dest)
    Write-Host "  Saved $dest ($((Get-Item $dest).Length) bytes)"
}

Write-Host "All raw webmaps cached successfully."
