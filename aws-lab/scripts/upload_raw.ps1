param(
    [Parameter(Mandatory = $true)]
    [string]$BucketName
)

$ErrorActionPreference = "Stop"

$projectRoot = Split-Path -Parent (Split-Path -Parent $PSScriptRoot)
$rawPath = Join-Path $projectRoot "data\amostra"

$files = @(
    "products.json",
    "events.jsonl",
    "reviews.jsonl"
)

foreach ($file in $files) {
    $source = Join-Path $rawPath $file
    $destination = "s3://$BucketName/raw/$file"

    if (-not (Test-Path $source)) {
        throw "Arquivo não encontrado: $source"
    }

    aws s3 cp $source $destination --only-show-errors

    if ($LASTEXITCODE -ne 0) {
        throw "Falha ao enviar: $file"
    }
}

Write-Output "Upload Raw concluído."
