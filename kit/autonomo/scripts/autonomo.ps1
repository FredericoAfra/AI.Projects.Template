# Modo autonomo: executa plano/plano.json sem supervisao, em lotes.
# Cada lote = uma sessao NOVA (contexto limpo) com o /goal nativo do Claude Code.
# Entre lotes confere o plano; para quando nao ha tarefa pronta ou nada avancou. No fim, revisao final.
# Uso: powershell -File scripts/autonomo.ps1 [-MaxLotes 10] [-UsdPorLote 5] [-TarefasPorLote 3]
# Modo auto (o classificador bloqueia acoes perigosas). Branch propria; nunca faz push.
param([int]$MaxLotes = 10, [double]$UsdPorLote = 5, [int]$TarefasPorLote = 3)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path "plano/plano.json")) { Write-Error "plano/plano.json nao existe. Crie o plano com /ai-kit:planejar." }
New-Item -ItemType Directory -Force .ai-kit | Out-Null
$log = ".ai-kit/autonomo-$(Get-Date -Format yyyyMMdd-HHmm).log"
$claude = if ($env:AIKIT_CLAUDE) { $env:AIKIT_CLAUDE } else { "claude" }  # sobrescrevivel em testes
$flags = @("--model", "sonnet", "--permission-mode", "auto", "--permission-prompts", "none", "--max-budget-usd", "$UsdPorLote")

# Mesma regra do estado.py (skill retomar): pendente/feito, sem comUsuario, dependencias em verificado/dispensada, sem as pendentes do dsh (motor dsh).
function Get-Prontas {
    $t = (Get-Content "plano/plano.json" -Raw -Encoding UTF8 | ConvertFrom-Json).tarefas
    $ok = @($t | Where-Object { $_.status -in @("verificado", "dispensada") } | ForEach-Object { $_.id })
    $p = $t | Where-Object {
        $x = $_
        ($x.status -in @("pendente", "feito")) -and (-not $x.comUsuario) -and
        (-not ($x.motor -eq "dsh" -and $x.status -eq "pendente")) -and
        (@($x.dependeDe | Where-Object { $_ -notin $ok }).Count -eq 0)
    } | ForEach-Object { $_.id }
    return (@($p) -join ",")
}

function Invoke-Meta([string]$meta) {
    try { $null | & $claude -p "/goal $meta" @flags | Tee-Object -FilePath $log -Append } catch { Write-Host $_ }
}

"Modo autonomo - ate $MaxLotes lotes de $TarefasPorLote tarefas, US`$ $UsdPorLote por lote - log em $log" | Tee-Object -FilePath $log
$antes = ""
for ($i = 1; $i -le $MaxLotes; $i++) {
    $agora = Get-Prontas
    if (-not $agora) { "Nenhuma tarefa pronta." | Tee-Object -FilePath $log -Append; break }
    if ($agora -eq $antes) { "Lote anterior nao avancou ($agora). Parando; veja plano/progresso.md." | Tee-Object -FilePath $log -Append; exit 2 }
    $antes = $agora
    "`n=== Lote $i/$MaxLotes - prontas: $agora ===" | Tee-Object -FilePath $log -Append
    Invoke-Meta ("Modo autonomo, sem perguntas ao usuario. Siga a skill /ai-kit:executar, mas pule a revisao final (sera feita depois): " +
        "conclua no maximo $TarefasPorLote tarefas prontas (verificado, ou registrada como aguardando-usuario ou falhou). " +
        "Tarefas comUsuario ou que precisem de decisao ficam como aguardando-usuario. Commit local a cada tarefa verificada; nunca push. " +
        "A meta esta cumprida quando plano/plano.json e plano/progresso.md registrarem o resultado de $TarefasPorLote tarefas deste lote " +
        "(ou de todas as prontas, se forem menos), ou apos 30 turnos.")
}

$resta = Get-Prontas
if ($resta) { "Limite de $MaxLotes lotes atingido. Restam: $resta." | Tee-Object -FilePath $log -Append; exit 1 }
"`n=== Revisao final ===" | Tee-Object -FilePath $log -Append
Invoke-Meta ("Modo autonomo, sem perguntas ao usuario. Faca a Revisao final da skill /ai-kit:executar (verificacaoGeral, verificador em opus " +
    "sobre o git diff da branch, checklist de conferencia no ambiente real, resumo). Problemas ALTA viram tarefas pendentes no plano; nao as execute. " +
    "A meta esta cumprida quando o resultado da revisao estiver registrado em plano/progresso.md, ou apos 20 turnos.")
"Fim. Abra o Claude Code e use /ai-kit:retomar para ver o resultado." | Tee-Object -FilePath $log -Append
