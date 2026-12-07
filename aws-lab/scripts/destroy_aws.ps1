param(
    [Parameter(Mandatory = $true)]
    [string]$BucketName
)

$ErrorActionPreference = "Stop"

aws s3 rm "s3://$BucketName" --recursive

if ($LASTEXITCODE -ne 0) {
    throw "Falha ao esvaziar o bucket. Terraform destroy cancelado."
}

$infraPath = Join-Path $PSScriptRoot "..\infra"
terraform "-chdir=$infraPath" destroy

if ($LASTEXITCODE -ne 0) {
    throw "Falha no terraform destroy."
}
