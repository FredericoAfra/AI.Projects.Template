# Modo autonomo: executa plano/plano.json sem supervisao com o /goal nativo do Claude Code.
# Uso: powershell -File scripts/autonomo.ps1 [-MaxTurnos 40] [-MaxUsd 15]
# Roda em modo auto (o classificador bloqueia acoes perigosas). Branch propria; nunca faz push.
param([int]$MaxTurnos = 40, [double]$MaxUsd = 15)
$ErrorActionPreference = "Stop"
Set-Location (Split-Path $PSScriptRoot -Parent)
if (-not (Test-Path "plano/plano.json")) { Write-Error "plano/plano.json nao existe. Crie o plano com /ai-kit:planejar." }
New-Item -ItemType Directory -Force .ai-kit | Out-Null
$log = ".ai-kit/autonomo-$(Get-Date -Format yyyyMMdd-HHmm).log"
$meta = "Modo autonomo, sem perguntas ao usuario. Siga a skill /ai-kit:executar ate nao haver tarefa pronta: " +
  "tarefas comUsuario ou que precisem de decisao ficam como aguardando-usuario; commit local a cada tarefa verificada; nunca push. " +
  "A cada tarefa, rode o script estado.py da skill retomar do plugin ai-kit com --conferir e mostre a saida. " +
  "A meta esta cumprida quando essa saida mostrar prontas=0 e a revisao final tiver sido registrada em plano/progresso.md, ou apos $MaxTurnos turnos."
Write-Host "Modo autonomo - ate $MaxTurnos turnos, teto US`$ $MaxUsd - log em $log"
Write-Host "Acompanhe em plano/progresso.md. Ctrl+C para parar."
claude -p "/goal $meta" --model sonnet --permission-mode auto --permission-prompts none --max-budget-usd $MaxUsd | Tee-Object -FilePath $log
