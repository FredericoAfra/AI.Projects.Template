# Changelog

## 3.2.1 — 2026-12-08
- Modo autônomo em lotes: `autonomo.sh|.ps1` abre uma sessão nova (contexto limpo) a cada N tarefas, confere o plano entre lotes, para se não houver avanço e faz a revisão final numa sessão própria. Argumentos: lotes, US$ por lote, tarefas por lote.
- `AIKIT_CLAUDE` permite trocar o executável do Claude (testes); stdin fechado para não esperar 3 s por lote.

## 3.2.0 — 2026-12-08 (retomar, /goal, grill-me, caveman)
Motivado pela análise de uso em painel-indicadores, painel-basemedicao e data-lab-scripts.
- Nova skill `retomar` (entrada do dia a dia): lê plano, progresso e git com `estado.py`, mostra onde parou e oferece as próximas ações; `retomar fim` registra a passagem de bastão.
- Hook `SessionStart` do plugin: uma linha com o estado do plano ao abrir a sessão.
- Modo autônomo com o `/goal` nativo (perfil `autonomo`, `scripts/autonomo.sh|.ps1`): modo auto e `--max-budget-usd` no lugar de `--dangerously-skip-permissions`. Removidos `ralph.sh` e `prompt.md`; `--profile ralph` vira `autonomo`.
- Contrato do `plano.json`: novos status `aguardando-usuario` e `dispensada`; campos opcionais `comUsuario` e `verificacaoReal`; `executar` converte status fora do contrato e fecha com checklist de conferência no ambiente real.
- Novas skills `grill-me` (sabatina antes de planejar) e `caveman` (respostas enxutas).
- `diagnostico`: agentes com prefixo `ai-kit:` eram contados como nunca usados.
- `fazer` encaminha para `retomar` e oferece `grill-me`; instalador indica as entradas certas; `validate` confere `hooks.json` e a versão do `marketplace.json`.

## 3.1.0 — 2026-11-25 (modelo por papel)
- Cada agente tem modelo e esforço fixos: `arquiteto`, `depurador`, `verificador`, `mentor-rigoroso` em opus/high; `executor`, `analista-dados` em sonnet/medium; `executor-leve` em haiku/low.
- Novos agentes: `arquiteto` (pedido → especificação confirmada → plano), `depurador` (causa raiz + teste de regressão), `executor-leve`.
- Nova skill `fazer`: porta de entrada com triagem (trivial / bug / funcionalidade) e roteamento por modelo; exige confirmação da especificação antes de programar.
- `planejar` delega ao `arquiteto`; tarefas ganham `agente` + `modelo`.
- `executar`: checagem rápida por tarefa com verificador em haiku; escalonamento haiku → sonnet → opus → depurador; revisão final em opus.
- Projetos instalados usam `"model": "opusplan"` na sessão principal.
- Ralph sobe um nível de modelo a cada tentativa falha.

## 3.0.0 — 2026-11-25 (enxugamento)
- Fluxo único **planejar → executar → verificar** com `plano/plano.json` como estado.
  - `planejar` classifica o esforço de cada tarefa (P/M/G) e define modelo e nível de esforço.
  - `executar` delega ao agente `executor` com esse modelo/esforço, em paralelo quando não há arquivos em comum, e sobe um nível quando a verificação falha.
  - Agente `verificador` (somente leitura) exige evidência por critério.
- `consultar-modelos`: Codex/ChatGPT, Gemini e Copilot pelos CLIs, somente leitura, em paralelo.
- `diagnostico`: relatório do histórico de sessões (custo, tokens, erros, skills nunca usadas, correções).
- `criar`: uma skill para regra, skill ou agente.
- Ralph usa `plano/plano.json`, modelo/esforço por tarefa e escalonamento automático.
- Removidos: prd, ralph (conversor), orquestrar, handoff, nova-*, planejador, pesquisador, revisor, biblioteca de regras, templates, `aikit sync/new/add-rule/list`, modo copy. Ver `docs/decisoes.md`.

## 2.0.0 — 2026-11-25
- Marketplace de plugins, CLI `aikit`, várias skills/agentes e biblioteca de regras (substituído na 3.0).

## 1.0 — versão inicial
- Agente mentor-rigoroso, skills PRD/Ralph, Ralph loop e devcontainer.
