$filePath = "d:\University Academics\Semester 2.5\AgriTech - Zybots\Data\scrapers\build_step3_datasets.ps1"
$txt = [System.IO.File]::ReadAllText($filePath, [System.Text.Encoding]::UTF8)
[System.IO.File]::WriteAllText($filePath, $txt, [System.Text.Encoding]::UTF8)

$tokens = $null
$errs = $null
$ast = [System.Management.Automation.Language.Parser]::ParseFile($filePath, [ref]$tokens, [ref]$errs)
if ($errs) {
    foreach ($e in $errs) {
        Write-Host ("Line {0}, Col {1}: {2}" -f $e.Extent.StartLineNumber, $e.Extent.StartColumnNumber, $e.Message)
    }
} else {
    Write-Host "SUCCESS: No syntax errors after UTF-8 BOM write!"
}
