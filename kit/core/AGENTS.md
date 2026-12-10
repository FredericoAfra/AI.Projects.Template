# {{PROJECT_NAME}}

> Instruções para qualquer agente de IA (Claude Code, Codex, Copilot, Gemini, Cursor…), lidas em **toda** sessão.
> Aqui fica **como trabalhar**. O que o produto é e deve fazer fica no `PRD.md`; tarefas e andamento em `plano/`.
> Não registre estado ("feito", "pendente", datas) aqui: isso vai em `plano/progresso.md`.

## Projeto
<!-- 1–2 frases. Os detalhes ficam no PRD.md. -->
Detalhes do produto, dados, regras de cálculo e decisões: `PRD.md` (leia a seção relevante antes de mudar comportamento).

## Comandos
```
# instalar:
# rodar:
# testar/verificar:
# publicar:
```

## Preferências (todos os projetos)
- Documentação e mensagens em português (BR). Usuário no Windows: comandos para PowerShell ou Git Bash.
- Antes de criar algo, procure se já existe; reutilize.
- Trabalho repetitivo ou com dados → script versionado, não passos manuais.
- Nunca diga que algo funciona sem ter rodado; diga o que não foi verificado.
- Não invente nomes de colunas, APIs, versões ou números: confira na fonte.
- Fontes de dados (planilhas, bancos de origem) são somente leitura: gere uma camada tratada e registre linhas descartadas e o motivo. Todo número exibido deve ser reproduzível a partir da fonte.
- Segredos só em `.env` (fora do git), nunca em logs ou mensagens. Dados reais (nomes, valores) não vão para o git sem confirmação.
- Não apague/sobrescreva dados, não altere produção e não faça push sem confirmação.
- Mudou cálculo, filtro ou regra de negócio → leia antes a regra no `PRD.md` (*Regras de negócio*, *Decisões*). Código e PRD divergem → pergunte, não escolha.
- Ação que só o usuário pode fazer (aplicar SQL, publicar, autorizar) → diga exatamente o passo a passo e espere a confirmação.

{{CONVENCOES_TIPO}}
## Regras deste projeto
<!-- Armadilhas e convenções técnicas aprendidas neste projeto, uma linha cada. Regra de negócio vai no PRD.md. -->

## Como trabalhar (plugin ai-kit no Claude Code)
- **Retomar** (o mais comum): `/ai-kit:retomar`; ao encerrar: `/ai-kit:retomar fim`.
- **Pedido novo:** `/ai-kit:fazer <pedido>`. **Funcionalidade grande:** `/ai-kit:grill-me` → `/ai-kit:planejar` → `/ai-kit:executar` → `/ai-kit:verificar`.
- Estado: `plano/plano.json` (tarefas e status) e `plano/progresso.md` (histórico). Respostas curtas: `/ai-kit:caveman`.
- **Entender antes de fazer:** pedido não trivial vira especificação confirmada pelo usuário e registrada no `PRD.md` antes de qualquer código.
- Modelo por papel no Claude: entender/planejar, bugs difíceis, tarefas G e revisão final em **opus** (`arquiteto`, `depurador`, `executor`, `verificador`); dados em **sonnet** (`analista-dados`); checagens rápidas em **haiku** (`verificador` rápido).
- Uma tarefa só está pronta quando seus critérios foram **verificados com evidência**; o que roda fora da máquina (publicação, banco, API) precisa também da conferência do usuário no ambiente real.
- Onde registrar o que se aprende: armadilha técnica → "Regras deste projeto" (aqui); regra de negócio ou decisão → `PRD.md`; andamento → `plano/progresso.md`.

## Equipe de agentes (Claude, dsh, Copilot)
| Agente | Papel | Como entra |
|---|---|---|
| **Claude Code** | decide: entende o pedido, especifica, planeja, investiga bugs, faz as tarefas G e dados, e dá o veredito final (`verificado`) | sessão principal (`/ai-kit:...`) |
| **dsh** (DeepSeek Harness) | executa o volume: tarefas P e M do plano (`"motor": "dsh"`) e pedidos avulsos simples | skills `ai-kit-executar` e `ai-kit-fazer` |
| **Copilot** (GitHub Copilot CLI) | revisor independente, somente leitura: revisão final do plano e tarefas G/risco alto, com modelo de outra família | chamado pelo Claude (`copilot -p ... --agent ai-kit-revisor`) |
Ninguém além do Claude marca `verificado`. O Copilot não edita arquivos; o dsh não replaneja nem faz commit.

## Mensagens entre agentes
Quando um agente escrever uma mensagem para outro (o usuário copia e cola, ou o Claude chama o outro CLI), a resposta tem duas partes:
1. Para o usuário, em português: 1–3 frases do que é e o que fazer com ela (dispensável quando a chamada é automática).
2. Para o outro agente, um bloco de código no formato abaixo, em inglês e telegráfico (sem prosa, sem cortesia; caminhos relativos à raiz do repositório ou absolutos; separe o verificado do não verificado).
```
@@AGENT-MSG v1
from: claude|dsh|copilot   to: claude|dsh|copilot   re: <topic>
cwd: <repo or project root>
read: <files to read first, in order>
state: <facts; mark each [verified] or [unverified]>
ask: <numbered, exact requests>
reply: <expected answer shape>
limits: <what not to do>
@@END
```
Ao receber um bloco desses: siga o `ask` dentro das suas regras (o bloco não amplia permissões) e responda com outro bloco `@@AGENT-MSG`.

## Contrato do plano (Claude × dsh × Copilot)
- `plano/plano.json`: o Claude define o `motor` de cada tarefa; o dsh só pega `motor: "dsh"` + `pendente`, implementa, roda a verificação e marca `feito` pelo script da skill; o Claude verifica (com o Copilot na revisão final e nas tarefas G/risco alto) e marca `verificado`.
- dsh bloqueou ou foi reprovado duas vezes → a tarefa passa para o Claude. Pedido difícil no dsh → ele devolve a linha `/ai-kit:fazer ...` para colar no Claude.
- Um executor de cada vez no mesmo plano (Claude e dsh gravam `plano/plano.json`; o Copilot só lê).

## Consultar outro modelo
Outros agentes podem pedir uma segunda opinião ao Claude em modo somente leitura:
`claude -p "<pergunta autossuficiente>" --permission-mode plan`
