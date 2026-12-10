# Changelog

## 3.5.0 — 2026-12-10 (equipe: Claude × dsh × Copilot)
- **Copilot como revisor independente** (só leitura): agente `copilot/agents/ai-kit-revisor.agent.md` (tools `read`/`search`, resposta em `@@AGENT-MSG` com veredito e achados por gravidade). `executar` o roda em paralelo ao `verificador` opus na revisão final e nas tarefas G/risco 2; `verificar` o usa como segunda opinião padrão; `consultar.py` chama `copilot -p ... -s --agent ai-kit-revisor` quando o agente está instalado. Só o Claude marca `verificado`.
- **Regras da equipe versionadas**: `equipe/regras.md` (papéis + formato `@@AGENT-MSG v1`, agora com `copilot`) é a fonte única; copiada literalmente no `AGENTS.md` dos projetos e no `CLAUDE.md` do kit (`validate` confere).
- `aikit equipe` (`aikit dsh` = atalho): instala skills do dsh, agente do Copilot e grava as regras num bloco marcado em `~/.claude/CLAUDE.md`, `~/.dsh/AGENTS.md` e `~/.copilot/copilot-instructions.md`, preservando o resto. Antes, essas regras globais eram feitas à mão e não se reproduziam em outra máquina.

## 3.4.0 — 2026-12-10 (dupla Claude × dsh)
- Novo lado **DeepSeek Harness (dsh)**: `dsh/skills/ai-kit-executar` (executa as tarefas `motor: "dsh"` do plano, um subagente por tarefa com papel `executor-leve`/`executor`, e marca `feito` pelo `plano_dsh.py`) e `dsh/skills/ai-kit-fazer` (triagem de pedidos avulsos: P/M no dsh, o resto vira a linha `/ai-kit:fazer` para o Claude). `aikit dsh` instala em `~/.dsh/skills` (sobrescreve arquivo a arquivo: com o dsh aberto, o Windows nega apagar as pastas); `validate` confere as skills do dsh.
- Contrato do `plano.json`: campo `motor` (`claude` | `dsh`; ausente = `claude`). `planejar`: P/M → dsh (`modelo: "dsh"`: o dsh escolhe a rota do perfil dele e registra a usada; `esforco` low/high é só dica, passado ao subagente apenas se a rota anunciar), G, dados e risco 2 → Claude.
- `executar`: não delega tarefas do dsh; verifica as que ele marcou `feito`; reprovada 1× volta ao dsh, 2× (ou bloqueada no dsh) passa ao Claude. `fazer`: trivial vira linha pronta para o dsh. `verificar`/`retomar`/`estado.py`: contam e mostram as tarefas do dsh; `--conferir` e `autonomo.sh|.ps1` ignoram as pendentes do dsh.
- `AGENTS.md` do projeto: seção *Dupla Claude × dsh* (o dsh lê o mesmo arquivo).
- Mensagens entre os dois (o usuário repassa): parte em português para o usuário + bloco `@@AGENT-MSG v1` em inglês telegráfico (`read`/`state`/`ask`/`reply`/`limits`). Regra no `AGENTS.md` do projeto, no `CLAUDE.md` do kit e nas instruções globais (`~/.claude/CLAUDE.md`, `~/.dsh/AGENTS.md`).
- `ai-kit-executar`: P usa a rota mais barata e M a mais forte que o dsh liberar; com uma rota só, avisa no resumo e bloqueia M que o modelo rápido não dá conta.

## 3.3.2 — 2026-12-08
- O kit instala um `.gitignore`: base (segredos `.env`/chaves, `settings.local.json`, Python, Node, arquivos do Office/sistema) + regras do tipo (`painel-web`: `config.js`, `supabase/.temp`, `.vercel`, `.netlify`; `apps-script`: `.clasp*.json`, `dados/`, planilhas; `automacao-python`: `dados/`, `logs/`, `historico/`, planilhas). Se o projeto já tem `.gitignore`, o `update` só acrescenta as regras que faltam (bloco `# ai-kit <versão>`, mantendo CRLF/LF) e nunca remove nada; arquivo que não é UTF-8 só gera aviso.
- Motivo: projeto novo sem `.gitignore` commitaria o `.env` no primeiro `git add .`.

## 3.3.1 — 2026-12-08
- Instalador: marcadores de tipo funcionam com templates em CRLF (clone no Windows); antes sobravam no AGENTS.md/PRD.md.

## 3.3.0 — 2026-12-08 (AGENTS.md × PRD.md, tipos de projeto)
- `AGENTS.md` só com **como trabalhar**: preferências gerais + convenções do tipo + "Regras deste projeto". Sem estado nem regras de negócio.
- Novo `PRD.md` (criado na instalação, do projeto): problema, usuários, fontes de dados, funcionalidades, regras de cálculo, decisões, glossário. O `arquiteto` o atualiza a cada especificação confirmada; `grill-me` grava as decisões nele; `verificar` confere contra ele. Substitui `plano/ESPECIFICACAO.md`.
- `aikit install --tipo painel-web|apps-script|automacao-python`: convenções no `AGENTS.md` e seções extras no `PRD.md`, tiradas do que os projetos reais aprenderam. Tipo fica no manifesto; `update` o preserva.
- `criar`: regra por tipo vai em `kit/tipos/<tipo>/agents.md`; `validate` confere os tipos e os marcadores.
- Regras de negócio chegam a quem implementa: campo opcional `prd` nas tarefas (Fx/Rx/Dx); `executar` e `fazer` colam o texto da regra no brief; `executor`, `depurador` e `analista-dados` consultam o PRD e param se código e PRD divergirem; `executor-leve` devolve BLOQUEADA se tocar regra não descrita; `verificador` trata divergência com o PRD como ALTA.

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
