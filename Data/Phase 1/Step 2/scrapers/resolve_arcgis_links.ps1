[Net.ServicePointManager]::SecurityProtocol = [Net.SecurityProtocolType]::Tls12

function Get-RedirectUrl($url) {
    try {
        $req = [System.Net.HttpWebRequest]::Create($url)
        $req.AllowAutoRedirect = $false
        $req.UserAgent = "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"
        $req.Timeout = 10000
        $resp = $req.GetResponse()
        $loc = $resp.Headers["Location"]
        $resp.Close()
        return $loc
    } catch {
        return $_.Exception.Message
    }
}

$shortlinks = @{
    "EC" = "https://arcg.is/0Wubja"
    "K_CaCl2" = "https://arcg.is/1fWHSS"
    "Mg" = "https://arcg.is/0vDWH8"
    "Fe" = "https://arcg.is/1HzTSb1"
    "Mn" = "https://arcg.is/Wnvaf"
    "Na" = "https://arcg.is/11aPm0"
    "Zn" = "https://arcg.is/1SDKKe0"
    "Cu" = "https://arcg.is/1iPTe1"
    "Al" = "https://arcg.is/POLSa"
    "Co" = "https://arcg.is/1niPbS"
    "Mo" = "https://arcg.is/1u4bff"
    "Pb" = "https://arcg.is/SG5Tj"
}

foreach ($key in $shortlinks.Keys) {
    $target = Get-RedirectUrl $shortlinks[$key]
    Write-Host "$key -> $target"
}
