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
- Modelo por papel: entender/planejar, bugs difíceis e revisão final em **opus** (`arquiteto`, `depurador`, `verificador`); tarefas médias em **sonnet** (`executor`, `analista-dados`); tarefas simples e checagens rápidas em **haiku** (`executor-leve`, `verificador` rápido).
- Uma tarefa só está pronta quando seus critérios foram **verificados com evidência**; o que roda fora da máquina (publicação, banco, API) precisa também da conferência do usuário no ambiente real.
- Onde registrar o que se aprende: armadilha técnica → "Regras deste projeto" (aqui); regra de negócio ou decisão → `PRD.md`; andamento → `plano/progresso.md`.

## Consultar outro modelo
Outros agentes podem pedir uma segunda opinião ao Claude em modo somente leitura:
`claude -p "<pergunta autossuficiente>" --permission-mode plan`
