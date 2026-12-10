# AI.Projects.Template — ai-kit

Kit mínimo para programar com IA (webapps, painéis, bots, sistemas pequenos) **rápido e sem erros**: entender o pedido → planejar → executar → verificar, com **um modelo por papel** — e em **dupla**: o **Claude Code** pensa (especifica, planeja, investiga bugs, faz as tarefas G e verifica tudo) o **DeepSeek Harness (dsh)** faz o volume de tarefas P e M, e o **GitHub Copilot** revisa de forma independente.

```
plugins/ai-kit/                ← plugin do Claude Code (vale para todos os projetos)
  skills/  retomar · fazer · grill-me · planejar · executar · verificar · caveman
           consultar-modelos · diagnostico · criar
  hooks/   ao abrir a sessão: uma linha com o estado do plano
  agents/  arquiteto · depurador · verificador · mentor-rigoroso   (opus)
           executor · analista-dados                               (sonnet)
           executor-leve                                           (haiku)
kit/                           ← arquivos copiados para cada projeto pelo aikit
  core/          AGENTS.md (como trabalhar), PRD.md (o produto), CLAUDE.md, .claude/settings.json, gitignore (vira .gitignore)
  tipos/         convenções por tipo de projeto: painel-web · apps-script · automacao-python
  autonomo/      scripts/autonomo.sh|.ps1 (plano sem supervisão via /goal)
  devcontainer/  .devcontainer/ (sandbox com firewall + Ollama)
equipe/regras.md               ← regras globais da equipe (papéis + formato @@AGENT-MSG)  ─┐
dsh/skills/                    ← skills do DeepSeek Harness: ai-kit-executar · ai-kit-fazer  ├ aikit equipe
copilot/agents/                ← agente do Copilot: ai-kit-revisor                           ─┘
aikit.py (.ps1/.sh)            ← install · update · status · validate · equipe
docs/decisoes.md               ← o que foi escolhido, por quê, e as alternativas
```

## Agentes e modelos (do mais complexo ao mais simples)

| Agente | Modelo / esforço | Papel |
|---|---|---|
| `arquiteto` | opus / high | Transforma o pedido em especificação (objetivo, exemplos, premissas, critérios) para você confirmar; monta o plano |
| `depurador` | opus / high | Bugs difíceis: reproduz, isola a causa raiz, corrige com teste de regressão |
| `verificador` | opus / high (final) · haiku / low (por tarefa) | Confere com evidência; não edita |
| `mentor-rigoroso` | opus / high | Crítica dura de planos e decisões |
| `executor` | sonnet / medium (opus em tarefa G) | Tarefas médias |
| `analista-dados` | sonnet / medium | Esquema, SQL, DAX, validação de números |
| `executor-leve` | haiku / low | Mudanças simples e bem especificadas |

Sessão principal: `opusplan` (configurado no `.claude/settings.json` do projeto) — Opus no modo plan, Sonnet no resto. Como o trabalho pesado já roda nos agentes Opus, a sessão pode ficar no Sonnet.

## Equipe: Claude × dsh × Copilot

| | Claude Code | dsh (DeepSeek Harness) | Copilot (GitHub Copilot CLI) |
|---|---|---|---|
| Fica com | entender, especificar, planejar, bugs/investigação, tarefas **G**, dados/números, **veredito final** | tarefas **P** e **M** do plano e pedidos avulsos simples (o volume) | **revisão independente** (só leitura): revisão final do plano e tarefas G/risco alto |
| Entrada | `/ai-kit:fazer`, `/ai-kit:retomar` | skills `ai-kit-executar` e `ai-kit-fazer` | chamado pelo Claude: `copilot -p ... --agent ai-kit-revisor` |
| Modelos | opus (pensar/verificar), sonnet (dados, escalonamento), haiku (checagem rápida) | a rota que o perfil do dsh oferecer (`modelo: "dsh"`): P a mais barata, M a mais forte liberada | o padrão da assinatura (outra família de modelos, de propósito) |

O contrato é o `plano/plano.json`: o `planejar` define o campo **`motor`** de cada tarefa (`dsh` para 0–3 pontos, `claude` para 4–5, dados e risco alto). No dsh, "execute as tarefas do plano" pega as `motor: "dsh"` prontas, implementa (um subagente por tarefa), roda a verificação e marca `feito` pelo script `plano_dsh.py` — nunca `verificado`. De volta ao Claude, `/ai-kit:executar` verifica o que o dsh fez: reprovou uma vez → volta ao dsh com os problemas; de novo (ou o dsh bloqueou) → passa ao Claude (`executor` sonnet → opus → `depurador`). Na revisão final (e nas tarefas G/risco 2), o Claude roda o `verificador` opus e o Copilot em paralelo, sem mostrar a um a conclusão do outro; só o Claude marca `verificado`. Os três leem o mesmo `AGENTS.md`; não rode Claude e dsh no mesmo plano ao mesmo tempo. Mensagens entre eles (o usuário repassa, ou o Claude chama o CLI) levam um bloco `@@AGENT-MSG v1` em inglês telegráfico — formato em `equipe/regras.md`.

Instalar (uma vez por máquina, vale para todos os projetos): `aikit equipe` — skills do dsh em `~/.dsh/skills`, agente do Copilot em `~/.copilot/agents` e as regras globais num bloco marcado em `~/.claude/CLAUDE.md`, `~/.dsh/AGENTS.md` e `~/.copilot/copilot-instructions.md` (o resto desses arquivos é preservado). Modelo "pro" para as tarefas M no dsh: no app, *Plugins → Subagent → Model selection*, e abra uma sessão nova. Chamar o dsh direto do Claude (`dsh --profile headless ...`) é possível, mas o modo headless não usa o login da conta: precisa de `DEEPSEEK_API_KEY`.

## O fluxo

```
/ai-kit:retomar ─────► (dia a dia) lê plano, progresso e git → "onde paramos" → você escolhe a próxima ação
/ai-kit:retomar fim ─► registra onde parou e o próximo passo no progresso.md

/ai-kit:fazer <pedido> ─► triagem
   ├─ trivial ─────────► executor-leve (haiku) ─► verificador rápido (haiku)
   ├─ bug ─────────────► depurador (opus) ─► verificador rápido
   └─ funcionalidade ──► (grande/vago: /ai-kit:grill-me) ─► arquiteto (opus): especificação ─► VOCÊ CONFIRMA
                         ─► /ai-kit:planejar  → plano/plano.json (tarefa → agente + modelo)
                         ─► /ai-kit:executar  → P: executor-leve · M: executor · G: executor/opus
                                                 cada tarefa: verificador rápido; falhou → sobe um nível
                                                 (haiku → sonnet → opus → depurador)
                         ─► /ai-kit:verificar → verificador opus no conjunto + 2ª opinião opcional

/ai-kit:caveman ────► respostas enxutas na sessão (menos tokens)
/ai-kit:diagnostico ► custo, tokens, erros, skills nunca usadas → o que melhorar
/ai-kit:criar ──────► nova regra, skill ou agente
```

**Esforço automático:** cada tarefa recebe pontos (escopo, clareza, risco, verificação). 0–1 = **P** (dsh, esforço low), 2–3 = **M** (dsh, esforço high), 4–5 = **G** (Claude, opus high), 6+ = dividir. Sem dsh no projeto: P = haiku, M = sonnet. Tarefas simples custam pouco; o modelo caro fica para o que é difícil.

**Execução autônoma:** usa o `/goal` nativo do Claude Code (substituiu o Ralph loop na 3.2). Na sessão: peça "modo autônomo" ao `/ai-kit:executar`, que entrega a linha `/goal ...` pronta. Sem supervisão: com o perfil `autonomo`, `bash scripts/autonomo.sh 10 5 3` (ou `scripts/autonomo.ps1 -MaxLotes 10 -UsdPorLote 5 -TarefasPorLote 3`) roda o plano em **lotes**: cada lote é uma sessão nova (contexto limpo, como no Ralph) com `claude -p "/goal ..."` em modo auto e teto de gasto (`--max-budget-usd`). Entre lotes o script confere o plano e para se não houver tarefa pronta ou se o lote não avançou; no fim, uma sessão faz a revisão final. Cada tarefa continua indo para o agente/modelo do plano. ⚠️ Use uma branch própria (ou o devcontainer); nunca faz push.

**Status das tarefas** (`plano.json`): `pendente` → `feito` → `verificado`; também `aguardando-usuario` (ação/decisão sua), `dispensada` (decidiu não fazer) e `falhou`. `comUsuario` marca tarefas suas; `verificacaoReal` lista o que só você confere no ambiente real (Apps Script, Supabase, deploy).

## AGENTS.md × PRD.md

| Arquivo | O que tem | Quem escreve | Lido |
|---|---|---|---|
| `AGENTS.md` | **como trabalhar**: suas preferências (iguais em todo projeto) + convenções do tipo + comandos e armadilhas técnicas deste projeto | kit (base e tipo) + você/agentes ("Regras deste projeto") | em toda sessão — manter curto |
| `PRD.md` | **o que construir**: problema, usuários, fontes de dados, funcionalidades com critérios, regras de cálculo, decisões, glossário | `grill-me` e `arquiteto` ao confirmar cada funcionalidade | quando precisa (especificar, verificar) |
| `plano/` | **andamento**: tarefas, status e histórico | `planejar`, `executar`, `retomar` | ao retomar |

Regra de bolso: armadilha técnica → `AGENTS.md`; regra de negócio ou decisão → `PRD.md`; "feito/pendente" → `plano/progresso.md`. Regra que vale para todos os projetos de um tipo → `kit/tipos/<tipo>/agents.md` aqui no kit.

## Instalação

Requisito: Python 3.8+. Uma vez por máquina (dentro da pasta do kit):

```powershell
Add-Content $PROFILE "`nfunction aikit { & '$PWD\aikit.ps1' @args }"
```

Em cada projeto:

```powershell
aikit install . --tipo painel-web        # tipos: painel-web | apps-script | automacao-python (opcional)
aikit install .                          # sem tipo: só as preferências gerais
aikit install . --profile autonomo       # + execução autônoma (/goal)
aikit install . --marketplace local      # plugin vindo desta pasta (sem precisar dar push)
aikit update .                           # traz melhorias; o que você editou vira <arquivo>.aikit-new
aikit status .
```

Depois abra o Claude Code na pasta e aceite instalar o plugin `ai-kit` (ou `/plugin marketplace add FredericoAfra/AI.Projects.Template` e `/plugin install ai-kit@ai-projects-template`).

## Outros modelos

A skill `consultar-modelos` chama os CLIs em **modo somente leitura**, usando suas assinaturas (sem chave de API):

| Modelo | Instalar | Login |
|---|---|---|
| OpenAI Codex / ChatGPT | `npm i -g @openai/codex` | `codex` |
| Google Gemini | `npm i -g @google/gemini-cli` | `gemini` |
| GitHub Copilot | `npm i -g @github/copilot` | `copilot` → `/login` |

O caminho inverso (Copilot/Gemini/Codex consultando o Claude) está descrito no `AGENTS.md` instalado: `claude -p "..." --permission-mode plan`.

## Melhorando o kit

1. `/ai-kit:diagnostico` em um projeto (ou `--todos`) → relatório de custo, erros, skills nunca usadas, correções frequentes.
2. Ajuste a skill/agente no kit, `python aikit.py validate`, suba a versão (`VERSION` + `plugin.json` + `marketplace.json`), registre no `CHANGELOG.md`, commit.
3. Nos projetos: `/plugin marketplace update` (skills/agentes) e `aikit update` (arquivos).
4. Para medir se uma skill ajuda de verdade: `claude plugin eval init` e `claude plugin eval` dentro de `plugins/ai-kit`.
