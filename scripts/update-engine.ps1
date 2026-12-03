<#
  update-engine.ps1 - Atualiza o MOTOR desta instancia a partir do laboratorio (a fonte da verdade).

  Atualiza SO o produto (engine, scripts, skills, onboarding, optional-mcps, docs + arquivos de
  produto do topo). NUNCA toca a sua camada: clients/, state.json, studio.yaml, _inbox/,
  alia.config.json, AGENTS.md, .gitignore. O script lista explicitamente o que E motor; tudo que
  nao esta nessa lista (os seus dados) nunca entra na copia, logo nunca e tocado.

  Seguranca em duas pontas:
    - ANTES de copiar: roda a prova do laboratorio. Lab vermelho => aborta sem tocar em nada.
    - DEPOIS de copiar: roda a prova desta instancia, pra confirmar que continua saudavel.

  Uso (rode da raiz da instancia):
    powershell -ExecutionPolicy Bypass -File scripts/update-engine.ps1            # aplica (diff-only)
    powershell -ExecutionPolicy Bypass -File scripts/update-engine.ps1 -Check     # so relata o que mudaria
    -From "<caminho>"   usa outra fonte (default: clients/alia-flow-lab)

  Modo de aplicacao: DIFF-ONLY. Compara lab -> instancia por hash SHA256 e copia SO os
  arquivos NOVOS/ALTERADOS; remove SO os que sumiram do lab (nas pastas de espelho).
  Arquivo que sumiu do lab NAO e apagado por padrao (e ORFAO: pode ser script/skill LOCAL da instancia,
  ex.: smoke privado do estudio, hooks ainda ligados no settings.json). So -Prune remove.
  -SemMerge pula as pastas de MERGE (.claude, docs, .opencode, .agents): instancia com settings.json e
  agentes proprios (o estudio) nao pode ter isso sobrescrito pelos arquivos da oficina.
  Antes de sobrescrever ou remover, o arquivo antigo ganha copia dentro do backup datado
  em _backups\ (o mesmo backup que ja guarda state/config - um backup so).

  -Check imprime o relatorio (NOVO / ALTERADO / REMOVIDO por pasta) sem tocar em nada.
  -DryRun e sinonimo de -Check (mantido por compatibilidade). UTF-8 sem BOM.
#>
param(
  [string]$From = "",
  [switch]$DryRun,
  [switch]$Check,
  [switch]$Prune,
  [switch]$SemMerge
)
if ($DryRun) { $Check = $true }

$ErrorActionPreference = "Stop"
$root = Split-Path -Parent $PSScriptRoot
$lab  = if ($From -ne "") { $From } else { Join-Path $root "clients\alia-flow-lab" }
# -From relativo (ou com ..) quebrava o Substring dos caminhos relativos: resolve para absoluto, sem barra no fim
if ($From -ne "") {
  if (-not [System.IO.Path]::IsPathRooted($lab)) { $lab = Join-Path (Get-Location).Path $lab }
  $lab = [System.IO.Path]::GetFullPath($lab).TrimEnd('\', '/')
}

Write-Host "=== Atualizar o motor (laboratorio -> esta instancia) ==="
Write-Host ("  fonte:   " + $lab)
Write-Host ("  destino: " + $root)

if (-not (Test-Path -LiteralPath $lab)) {
  # Instalacao SEM laboratorio local (o caso normal de quem recebeu o pacote pronto - beta).
  # Nao e erro da pessoa: explica em linguagem simples como atualizar e sai limpo.
  Write-Host ""
  Write-Host "Esta instalacao nao tem uma oficina de atualizacao local - e o normal do pacote publico."
  Write-Host ""
  $online = Join-Path $root "scripts\update-online.ps1"
  if (Test-Path -LiteralPath $online) {
    Write-Host "Atualizacao automatica: rode  scripts\update-online.ps1  (ou o atalho atualizar-alia.bat)."
    Write-Host "Ele baixa a versao nova do GitHub, faz backup e troca SO o motor - seus dados"
    Write-Host "(studio/, clientes, estado, memoria) nunca sao tocados; se algo falhar, ele reverte."
    Write-Host "Prever antes de aplicar:  scripts\update-online.ps1 -Check"
  } else {
    Write-Host "Como atualizar: quando houver versao nova, voce recebe um novo pacote (zip)."
    Write-Host "Descompacte ele POR CIMA desta mesma pasta. Seus dados (studio/, clientes,"
    Write-Host "memoria) nao sao tocados: a atualizacao troca so o motor."
  }
  Write-Host ""
  Write-Host "Guia completo: PRIMEIROS-PASSOS.md (nesta pasta)."
  exit 0
}
if (-not (Test-Path -LiteralPath (Join-Path $lab "engine\constitution.md"))) {
  Write-Host ("[ERRO] nao parece um laboratorio Alia Flow valido (faltou engine\constitution.md): " + $lab)
  Write-Host "       Abortei sem tocar em nada."
  exit 1
}

$verLab  = ((Get-Content (Join-Path $lab  "VERSION") -ErrorAction SilentlyContinue) -join "").Trim()
$verInst = ((Get-Content (Join-Path $root "VERSION") -ErrorAction SilentlyContinue) -join "").Trim()
Write-Host ("  versao no lab:       " + $verLab)
Write-Host ("  versao na instancia: " + $verInst)
Write-Host ("  modo: " + $(if ($Check) { "CHECK (so relata o que mudaria, nada muda)" } else { "APLICAR (diff-only)" }))
Write-Host ""

# --- Portao: so propaga o que esta verde (no -Check nao ha propagacao, entao pula o portao) ---
$labCheck = Join-Path $lab "v2\proof\check.py"
if ($Check) {
  Write-Host "1/3 (modo CHECK - portao do lab pulado, nada sera propagado)"
} else {
  $pyOk = $false
  try { $pyv = & python --version 2>&1; $pyOk = (($LASTEXITCODE -eq 0) -and ("$pyv" -match 'Python 3')) } catch { $pyOk = $false }
  if (-not $pyOk) {
    Write-Host "[ERRO] Python 3 nao encontrado: a prova (check.py) roda nele e sem ela nao propago nada. Abortei sem tocar em nada."
    exit 1
  }
  Write-Host "1/3 Validando o laboratorio (so propaga motor que passa no check.py)..."
  $labOk = $false
  if (Test-Path -LiteralPath $labCheck) {
    Push-Location $lab
    try { & python $labCheck *> $null; $labOk = ($LASTEXITCODE -eq 0) } catch { $labOk = $false }
    finally { Pop-Location }
  }
  if (-not $labOk) {
    Write-Host "[ERRO] o laboratorio NAO esta verde (ou nao tem v2\proof\check.py). Abortei sem tocar em nada."
    Write-Host "       Rode  python clients\alia-flow-lab\v2\proof\check.py  para ver o que falta."
    exit 1
  }
  Write-Host "    laboratorio OK (check.py verde)."
}
Write-Host ""

# --- O que e PRODUTO (atualiza) vs o que e SEU (nunca aparece aqui, logo nunca e tocado) ---
$engineDirs   = @("engine","scripts","skills","onboarding","optional-mcps","v2")     # 100% produto: espelha
# .opencode e .agents entram como MERGE (nao espelho) de proposito, v1.65.0: o produto atualiza o
# comando /alia e a skill $alia, mas .opencode/agent/ pode conter Specialists que a INSTANCIA gerou
# localmente (squad-bridge -Mode opencode) - espelhar apagaria material do operador.
$mergeDirs    = @(".claude","docs",".opencode",".agents")                             # soma (preserva local: docs do produto atualizam, mas planos/docs locais do operador nao sao apagados)
$productFiles = @("README.md","PRIMEIROS-PASSOS.md","VERSION","CHANGELOG.md","LICENSE","CREDITS.md","opencode.json","iniciar-alia.bat","atualizar-alia.bat","reverter-alia.bat",".gitattributes")
# Camada do operador, intocada: clients/  state.json  studio.yaml  _inbox/  alia.config.json  AGENTS.md  .gitignore

# --- GUARDA DE SEGURANCA DOS DADOS (nunca estragar info do usuario: clientes, estado, config) ---
# (1) A camada de dados do operador NUNCA pode entrar no conjunto de copia. Se um dia alguem editar as
#     listas acima e incluir 'clients', 'state.json' etc. por engano, ABORTA antes de tocar em nada.
$protected = @("clients","state.json","studio.yaml","_inbox","alia.config.json","AGENTS.md",".gitignore",".git")
$copySet = @($engineDirs + $mergeDirs + $productFiles)
$overlap = @($copySet | Where-Object { $protected -contains $_ })
if ($overlap.Count -gt 0) {
  Write-Host ("[ABORTADO] guarda de seguranca: o update tentaria tocar a sua camada de dados (" + ($overlap -join ", ") + "). Nada foi alterado.")
  exit 1
}
# (2) Backup automatico do registro/config ANTES de tocar no motor (recuperavel). clients/ (grande)
#     nunca e copiado nem tocado - so estes arquivos-chave pequenos ganham copia de seguranca datada.
$bkp = $null
if (-not $Check) {
  $stampB = (Get-Date).ToString("yyyyMMdd-HHmmss")
  $bkp = Join-Path $root ("_backups\pre-update-" + $verInst + "-para-" + $verLab + "-" + $stampB)
  New-Item -ItemType Directory -Force -Path $bkp | Out-Null
  foreach ($cf in @("state.json","studio.yaml","alia.config.json")) {
    $cp = Join-Path $root $cf
    if (Test-Path -LiteralPath $cp) { Copy-Item -LiteralPath $cp -Destination (Join-Path $bkp $cf) -Force }
  }
  Write-Host ("    [backup]  registro + config salvos (recuperavel) em _backups\" + (Split-Path $bkp -Leaf))
}

# --- Diff-only: compara lab -> instancia por hash e age SO no que mudou ---
function Get-Sha256([string]$path) {
  return (Get-FileHash -LiteralPath $path -Algorithm SHA256).Hash
}
# Devolve o diff de uma pasta espelhada: listas de caminhos RELATIVOS New/Changed/Removed.
# $excludePrefixes: caminhos relativos (prefixo, com \) que sao ESTADO LOCAL DA INSTANCIA (nao
# motor) - ficam de fora do espelho por completo: nunca copiados, nunca removidos.
function Get-MirrorDiff([string]$srcDir, [string]$dstDir, [string[]]$excludePrefixes = @()) {
  $new = @(); $changed = @(); $removed = @()
  function Test-Excluded([string]$rel, [string[]]$prefixes) {
    foreach ($p in $prefixes) { if ($rel -eq $p -or $rel.StartsWith($p + "\")) { return $true } }
    return $false
  }
  $srcFiles = @{}
  if (Test-Path -LiteralPath $srcDir) {
    foreach ($f in (Get-ChildItem -LiteralPath $srcDir -Recurse -File)) {
      $rel = $f.FullName.Substring($srcDir.Length).TrimStart('\')
      if (Test-Excluded $rel $excludePrefixes) { continue }
      $srcFiles[$rel] = $f.FullName
    }
  }
  $dstFiles = @{}
  if (Test-Path -LiteralPath $dstDir) {
    foreach ($f in (Get-ChildItem -LiteralPath $dstDir -Recurse -File)) {
      $rel = $f.FullName.Substring($dstDir.Length).TrimStart('\')
      if (Test-Excluded $rel $excludePrefixes) { continue }
      $dstFiles[$rel] = $f.FullName
    }
  }
  foreach ($rel in $srcFiles.Keys) {
    if (-not $dstFiles.ContainsKey($rel)) { $new += $rel }
    elseif ((Get-Sha256 $srcFiles[$rel]) -ne (Get-Sha256 $dstFiles[$rel])) { $changed += $rel }
  }
  foreach ($rel in $dstFiles.Keys) {
    if (-not $srcFiles.ContainsKey($rel)) { $removed += $rel }
  }
  return @{ New = @($new | Sort-Object); Changed = @($changed | Sort-Object); Removed = @($removed | Sort-Object) }
}
# Salva a versao ATUAL do arquivo da instancia dentro do backup datado, preservando o caminho.
function Backup-InstanceFile([string]$bkpRoot, [string]$topDir, [string]$rel, [string]$fullPath) {
  $dest = Join-Path (Join-Path $bkpRoot $topDir) $rel
  $destDir = Split-Path -Parent $dest
  New-Item -ItemType Directory -Force -Path $destDir | Out-Null
  Copy-Item -LiteralPath $fullPath -Destination $dest -Force
}

$totNew = 0; $totChanged = 0; $totRemoved = 0
$overlayReport = New-Object System.Collections.Generic.List[string]  # TASK-213 item 5b: persiste o Get-MirrorDiff em studio/instance-overlay.md

if ($Check) { Write-Host "2/3 Comparando o motor (lab -> instancia)..." }
else        { Write-Host "2/3 Atualizando o motor (diff-only)..." }

foreach ($d in $engineDirs) {
  $src = Join-Path $lab $d
  if (-not (Test-Path -LiteralPath $src)) { continue }
  $dst = Join-Path $root $d
  # rsi/_archive e rsi/_candidates sao ESTADO LOCAL DA INSTANCIA (lineage de RSI desta
  # instalacao), nao motor - nunca propagados nem apagados pelo espelho (ver engine/rsi/rsi.md).
  $excl = if ($d -eq "engine") { @("rsi\_archive","rsi\_candidates") } elseif ($d -eq "v2") { @("lib\skills.lock.json","proof\__pycache__","proof\_sandbox","proof\_sandbox2","proof\_sandbox_check","proof\_sandbox_task") } else { @() }
  $diff = Get-MirrorDiff $src $dst $excl
  $n = $diff.New.Count; $c = $diff.Changed.Count; $r = $diff.Removed.Count
  Write-Host ("    [motor]   " + $d + "\ (espelho diff-only): " + $n + " NOVO, " + $c + " ALTERADO, " + $r + $(if ($Prune) { " REMOVIDO" } else { " ORFAO (mantidos; -Prune remove)" }))
  foreach ($rel in $diff.New)     { Write-Host ("        NOVO      " + $d + "\" + $rel) }
  foreach ($rel in $diff.Changed) { Write-Host ("        ALTERADO  " + $d + "\" + $rel) }
  foreach ($rel in $diff.Removed) { Write-Host ("        " + $(if ($Prune) { "REMOVIDO" } else { "ORFAO (mantido)" }) + "  " + $d + "\" + $rel) }
  $totNew += $n; $totChanged += $c; $totRemoved += $r
  [void]$overlayReport.Add("### " + $d + "/ (espelho diff-only, motor)")
  [void]$overlayReport.Add("- NOVO: " + $n + " | ALTERADO: " + $c + " | REMOVIDO: " + $r)
  foreach ($rel in $diff.New)     { [void]$overlayReport.Add("  - NOVO      " + $d + "/" + $rel.Replace('\','/')) }
  foreach ($rel in $diff.Changed) { [void]$overlayReport.Add("  - ALTERADO  " + $d + "/" + $rel.Replace('\','/')) }
  foreach ($rel in $diff.Removed) { [void]$overlayReport.Add("  - REMOVIDO  " + $d + "/" + $rel.Replace('\','/')) }
  [void]$overlayReport.Add("")
  if ($Check) { continue }
  foreach ($rel in $diff.New) {
    $to = Join-Path $dst $rel
    New-Item -ItemType Directory -Force -Path (Split-Path -Parent $to) | Out-Null
    Copy-Item -LiteralPath (Join-Path $src $rel) -Destination $to -Force
  }
  foreach ($rel in $diff.Changed) {
    $to = Join-Path $dst $rel
    Backup-InstanceFile $bkp $d $rel $to
    Copy-Item -LiteralPath (Join-Path $src $rel) -Destination $to -Force
  }
  foreach ($rel in $diff.Removed) {
    if (-not $Prune) { continue }   # causa dos 26 REMOVIDO: espelho apagava arquivo LOCAL da instancia
    $to = Join-Path $dst $rel
    Backup-InstanceFile $bkp $d $rel $to
    Remove-Item -LiteralPath $to -Force
  }
  # limpa pastas que ficaram vazias depois das remocoes (o /MIR fazia isso; aqui e cirurgico)
  if (Test-Path -LiteralPath $dst) {
    $empties = @(Get-ChildItem -LiteralPath $dst -Recurse -Directory | Sort-Object { $_.FullName.Length } -Descending)
    foreach ($dir in $empties) {
      if (@(Get-ChildItem -LiteralPath $dir.FullName -Force).Count -eq 0) { Remove-Item -LiteralPath $dir.FullName -Force }
    }
  }
}
# Lock de skills: o do produto so tem as skills que ele entrega; o da instancia tem tambem as de oficio dela.
# O espelho acima NUNCA toca em v2\lib\skills.lock.json; aqui so as entradas do produto entram no da instancia.
$lockProd = Join-Path $lab "v2\lib\skills.lock.json"
if ((-not $Check) -and (Test-Path -LiteralPath $lockProd)) {
  $lockInst = Join-Path $root "v2\lib\skills.lock.json"
  if (Test-Path -LiteralPath $lockInst) { Backup-InstanceFile $bkp "v2" "lib\skills.lock.json" $lockInst }
  & python (Join-Path $lab "v2\bin\skills_lock.py") --mesclar $lockProd --lock $lockInst
  if ($LASTEXITCODE -ne 0) { Write-Host "[ERRO] nao consegui mesclar o lock de skills (o da instancia ficou como estava)."; exit 1 }
}
foreach ($d in $mergeDirs) {
  if ($SemMerge) { Write-Host ("    [merge]   " + $d + "\ PULADO (-SemMerge)"); continue }
  $src = Join-Path $lab $d
  if (Test-Path -LiteralPath $src) {
    Write-Host ("    [merge]   " + $d + "\ (soma - preserva ajustes locais)")
    # Get-MirrorDiff aqui e SO LEITURA (nunca troca o robocopy abaixo, que continua sendo quem
    # de fato aplica o merge): serve pra REGISTRAR o overlay - arquivo que existe no destino mas
    # nao no lab e customizacao LOCAL desta instancia, preservada de proposito pelo merge.
    $mergeDiff = Get-MirrorDiff $src (Join-Path $root $d) @()
    [void]$overlayReport.Add("### " + $d + "/ (merge - soma, preserva ajustes locais)")
    [void]$overlayReport.Add("- do lab, NOVO/ALTERADO nesta rodada: " + $mergeDiff.New.Count + "/" + $mergeDiff.Changed.Count)
    [void]$overlayReport.Add("- SO NESTA INSTANCIA (overlay local, nao existe no lab, preservado pelo merge): " + $mergeDiff.Removed.Count)
    foreach ($rel in $mergeDiff.Removed) { [void]$overlayReport.Add("  - LOCAL  " + $d + "/" + $rel.Replace('\','/')) }
    [void]$overlayReport.Add("")
    if ($Check) { robocopy $src (Join-Path $root $d) /E /L /NFL /NDL /NP /NS /NC /NJH /NJS | Out-Null }
    else {
      # o merge SOBRESCREVE arquivo do mesmo caminho (ex.: .claude/settings.json): guarda a versao local no backup antes
      foreach ($rel in $mergeDiff.Changed) {
        Backup-InstanceFile $bkp $d $rel (Join-Path (Join-Path $root $d) $rel)
        if ($rel -ieq "settings.json") { Write-Host ("        [AVISO] " + $d + "\settings.json local sera substituido pelo do motor; a sua versao ficou em _backups\" + (Split-Path $bkp -Leaf) + "\" + $d) }
      }
      robocopy $src (Join-Path $root $d) /E /NFL /NDL /NP /NS /NC /NJH /NJS | Out-Null
      if ($LASTEXITCODE -ge 8) { Write-Host ("[ERRO] merge de " + $d + " falhou (robocopy " + $LASTEXITCODE + "). Arquivos antigos em _backups\" + (Split-Path $bkp -Leaf)); exit 1 }
    }
  }
}
foreach ($f in $productFiles) {
  $src = Join-Path $lab $f
  if (-not (Test-Path -LiteralPath $src)) { continue }
  $dstF = Join-Path $root $f
  if (-not (Test-Path -LiteralPath $dstF)) {
    Write-Host ("    [arquivo] " + $f + " (NOVO)")
    $totNew += 1
    if (-not $Check) { Copy-Item -LiteralPath $src -Destination $dstF -Force }
  } elseif ((Get-Sha256 $src) -ne (Get-Sha256 $dstF)) {
    Write-Host ("    [arquivo] " + $f + " (ALTERADO)")
    $totChanged += 1
    if (-not $Check) {
      Backup-InstanceFile $bkp "_arquivos-topo" $f $dstF
      Copy-Item -LiteralPath $src -Destination $dstF -Force
    }
  }
}
Write-Host ""
Write-Host ("    Total: " + $totNew + " NOVO, " + $totChanged + " ALTERADO, " + $totRemoved + $(if ($Prune) { " REMOVIDO" } else { " ORFAO mantidos" }) + $(if ($Check) { " (nada aplicado)" } else { " aplicados" }))
Write-Host ""

# TASK-213 (item 5b): persiste o Get-MirrorDiff em studio/instance-overlay.md no DESTINO - registro
# do que diferencia esta instancia do lab, no momento do update (motor: diff aplicado; merge:
# customizacao local preservada). So grava quando de fato aplica (nao em -Check, que nao toca nada).
if (-not $Check) {
  $overlayPath = Join-Path (Join-Path $root "studio") "instance-overlay.md"
  $overlayDir = Split-Path -Parent $overlayPath
  if (-not (Test-Path -LiteralPath $overlayDir)) { New-Item -ItemType Directory -Force -Path $overlayDir | Out-Null }
  $overlayGeradoEm = "gerado em: " + (Get-Date).ToString("o")
  $overlayLabLine = "lab: " + $lab
  $overlayInstLine = "instancia: " + $root
  $overlayVerLine = "versao lab: " + $verLab + " | versao instancia (antes deste update): " + $verInst
  $overlayHeader = @(
    "# Instance Overlay - o que diferencia esta instancia do laboratorio",
    "",
    "> Gerado por scripts/update-engine.ps1 a cada update aplicado (TASK-213, item 5b). Persiste o",
    "> Get-MirrorDiff que o script ja calcula - antes disto o diff so aparecia no console e sumia.",
    ">",
    "",
    $overlayGeradoEm,
    $overlayLabLine,
    $overlayInstLine,
    $overlayVerLine,
    ""
  )
  $overlayTxt = ($overlayHeader + $overlayReport) -join "`r`n"
  [System.IO.File]::WriteAllText($overlayPath, $overlayTxt, (New-Object System.Text.UTF8Encoding($false)))
  Write-Host ("    [overlay] registro persistido em studio\instance-overlay.md")
}

if ($Check) {
  Write-Host "CHECK: nada foi alterado. Rode sem -Check para aplicar exatamente o relatorio acima."
  Write-Host "Sua camada (clients/, state.json, studio.yaml, alia.config.json, AGENTS.md) nunca e tocada."
  exit 0
}

Write-Host "3/3 Validando esta instancia depois do update..."
Write-Host ""
# TASK-782 (achado da coordenadora): a validacao pos-update chamava scripts/smoke-test-studio.ps1,
# que e o espelho de teste PRIVADO do estudio do operador (titulo do proprio arquivo: "Smoke Test -
# " + nome do estudio) - nunca viaja no pacote/produto (esta na lista de caminhos internos do
# .gitignore e de check-public-surface.ps1). Quem instala a 1.83.0 nao tem esse arquivo: a copia
# dava certo e a validacao morria com "comando nao encontrado", fazendo update bom parecer update
# quebrado. Medido: smoke-test.ps1 (generico, sem dado de nenhum Client, viaja em TODO pacote) ja e
# desenhado pra rodar tanto na oficina quanto contra uma "instancia ja aplicada" (comentarios do
# proprio arquivo, secao README/GUARD-NUM) - e a validacao certa aqui, nao um remendo do estudio
# especifico do operador.
$validationScript = Join-Path $root "v2\proof\check.py"
if (-not (Test-Path -LiteralPath $validationScript)) {
  Write-Host ("[RESSALVA] Validacao pos-update NAO RODOU nesta instancia: arquivo ausente -> " + $validationScript)
  Write-Host "=== MOTOR ATUALIZADO (copia concluida). Validacao pos-update pulada - veja a ressalva acima. Seus clientes e dados intactos. ==="
  exit 0
}
Push-Location $root
try { & python $validationScript; $rc = $LASTEXITCODE } catch { $rc = 1 } finally { Pop-Location }
Write-Host ""
if ($rc -eq 0) {
  Write-Host "=== MOTOR ATUALIZADO (instancia ALL GREEN). Seus clientes e dados intactos. ==="
} else {
  Write-Host "=== ATENCAO: update aplicado, mas a prova da instancia acusou falha acima. Verifique. ==="
  Write-Host ("    Para desfazer: copie de volta o conteudo de " + $bkp + " (cada arquivo no mesmo caminho relativo).")
}
exit $rc
