# Instalador genérico do Active AI Memory para qualquer projeto (Windows PowerShell 5.1+ / 7+).
# Uso: powershell -NoProfile -ExecutionPolicy Bypass -File ".\instalar.ps1" -Destino "C:\caminho\do\projeto"
param(
  [Parameter(Mandatory = $true)]
  [string]$Destino
)
$ErrorActionPreference = 'Stop'
$utf8NoBom = New-Object System.Text.UTF8Encoding($false)

$destAbs = (Resolve-Path $Destino).Path
$ignorar = $env:ACTIVE_MEMORY_IGNORE
if ($ignorar) {
  foreach ($padrao in ($ignorar -split '[,;]')) {
    $p = $padrao.Trim()
    if ($p -and $destAbs -like "*$p*") {
      throw "Recusado: destino bloqueado por ACTIVE_MEMORY_IGNORE ($p)."
    }
  }
}

# Preserva 100% da memória existente; cria esqueleto inicial se .fenix não existir
if (-not (Test-Path (Join-Path $destAbs ".fenix"))) {
  New-Item -ItemType Directory -Force -Path (Join-Path $destAbs ".fenix\memoria") | Out-Null
  $estPath = Join-Path $destAbs ".fenix\ESTADO.md"
  if (-not (Test-Path $estPath)) {
    [System.IO.File]::WriteAllText($estPath, "# Onde paramos`n`n## NÃO FAZER`n- (registre aqui regras críticas do projeto)`n", $utf8NoBom)
  }
}

$orig = $PSScriptRoot
$dirTool = Join-Path $destAbs "ferramentas\memoria-ativa"
New-Item -ItemType Directory -Force -Path $dirTool | Out-Null

foreach ($arq in @("memoria_ativa.py", "autoaprendizado.py", "mcp_memoria.py", "benchmark.py")) {
  $src = Join-Path $orig $arq
  $dst = Join-Path $dirTool $arq
  if (Test-Path $src) {
    $mesmo = $false
    if (Test-Path $dst) {
      $mesmo = (python -c "import os,sys; print(1 if os.path.samefile(sys.argv[1], sys.argv[2]) else 0)" $src $dst) -eq "1"
    }
    if (-not $mesmo) { Copy-Item -Force $src $dst }
  }
}

$dstPy = Join-Path $dirTool "memoria_ativa.py"
python $dstPy --raiz $destAbs instalar-hooks
if ($LASTEXITCODE -ne 0) { throw "Falha ao configurar hooks em $destAbs" }
python $dstPy --raiz $destAbs gerar-arvore
if ($LASTEXITCODE -ne 0) { throw "Falha ao gerar árvore do projeto em $destAbs" }
python $dstPy --raiz $destAbs indexar --forcar
if ($LASTEXITCODE -ne 0) { throw "Falha ao indexar memória em $destAbs" }
Write-Host "Active AI Memory v3.0 instalado com sucesso em: $destAbs" -ForegroundColor Green
