---
name: executar
description: "Executa o plano em plano/plano.json orquestrando subagentes: entrega cada tarefa ao agente e modelo definidos no plano (executor-leve/haiku, executor/sonnet, executor/opus), roda tarefas independentes em paralelo, confere cada uma com o verificador em modo rápido (haiku), escala quando falha e faz a revisão final em opus. Use quando o usuário pedir para executar, implementar ou continuar o plano, ou rodar o plano sozinho (modo autônomo)."
---

# Executar o plano

Você é o **orquestrador**: decide, delega e confere. Não implemente tarefas você mesmo.

## Antes de começar
- Leia `plano/plano.json` e as últimas entradas de `plano/progresso.md`. Sem plano → `/ai-kit:planejar`.
- Confira/crie a branch do plano, se o projeto usa git.
- Status fora do contrato (ver tabela na skill `planejar`) → converta antes de seguir (ex.: `concluida` sem veredito → `feito`; `parcial` → `pendente` com nota) e avise o usuário.

## Ciclo
1. **Prontas:** `status` `pendente` (ou `feito` sem veredito) com todas as `dependeDe` em `verificado` ou `dispensada`.
2. **Do usuário:** pronta com `comUsuario: true` → não delegue; mostre os passos ao usuário, marque `aguardando-usuario` e siga com as outras. Quando ele confirmar → `verificado` (anote "confirmado pelo usuário em <data>").
3. **Paralelo:** prontas sem arquivos em comum → várias chamadas de agente na mesma mensagem.
4. **Delegar:** agente = `tarefa.agente` (padrão pelo tamanho: P `executor-leve`, M/G `executor`), passando **`model` = `tarefa.modelo`** e **`effort` = `tarefa.esforco`**. Brief autossuficiente: id, descrição, arquivos, critérios, comandos de verificação, aprendizados anteriores relevantes e o **texto** das seções do `PRD.md` listadas em `tarefa.prd` (cole a regra, não só o id). Ao voltar: `status: "feito"`.
5. **Checagem rápida:** `verificador` com **`model: haiku`, `effort: low`**, passando critérios, arquivos e comandos.
6. **Resultado:**
   - APROVADO → `status: "verificado"`.
   - REPROVADO / BLOQUEADA → some 1 em `tentativas` e escale com os problemas apontados:
     `executor-leve (haiku)` → `executor (sonnet)` → `executor (opus/high)` → `depurador (opus)`.
   - Falhou também no `depurador` → `status: "falhou"`, motivo em `notas`, pare e pergunte ao usuário.
   - Precisa de decisão ou ação do usuário → `aguardando-usuario`, o quê em `notas`.
7. **Registrar** a cada tarefa: `status`/`tentativas`/`notas` em `plano/plano.json`; em `plano/progresso.md`: `## <data hora> T0X — <status> (<agente>/<modelo>)` + arquivos, evidência, aprendizados. Aprendizado permanente: armadilha técnica → proponha uma linha em *Regras deste projeto* do `AGENTS.md`; regra de negócio ou decisão do usuário → `PRD.md`.
8. Repita até não haver tarefas prontas.

## Revisão final (obrigatória)
1. Rode `verificacaoGeral`.
2. `verificador` com o modelo padrão (**opus**) sobre o conjunto das mudanças (`git diff` da branch) e os critérios do plano.
3. Problemas ALTA → volte ao ciclo com tarefas de correção.
4. **Conferência no ambiente real:** junte o `verificacaoReal` das tarefas verificadas nesta rodada num checklist numerado para o usuário (o que abrir, o que fazer, o que deve aparecer). Registre no `progresso.md` como `Conferência real — pendente`. Quando o usuário confirmar, anote "conferido no ambiente real em <data>" nas `notas` das tarefas; se algo falhar, crie tarefa de correção.
5. Resuma: verificadas / escaladas (quais e por quê) / falhas / esperando o usuário / o que **não** foi verificado. Escalações frequentes indicam estimativa errada — mencione.

## Modo autônomo (sem supervisão)
Usa o `/goal` nativo do Claude Code: a sessão continua turno após turno, e um modelo rápido confere a condição ao fim de cada turno. Uma skill não consegue iniciar o `/goal`; quem inicia é o usuário, ou o script `scripts/autonomo.sh|.ps1` do perfil `autonomo` (lotes em sessões novas — preferível para planos longos). Quando o usuário pedir modo autônomo, entregue a linha pronta para colar (com o caminho já completo):
```
/goal Siga a skill /ai-kit:executar até não haver tarefa pronta. A cada tarefa, rode python "${CLAUDE_SKILL_DIR}/../retomar/scripts/estado.py" --conferir e mostre a saída. A meta está cumprida quando essa saída mostrar prontas=0 e a revisão final tiver sido feita, ou após 40 turnos.
```
- Sessão em **modo auto** (`Shift+Tab`) para não parar em permissões; sem push e sem ações irreversíveis.
- Tarefas `comUsuario` e `aguardando-usuario` ficam para o usuário; o modo autônomo só registra.
- Parar: `/goal clear`.

## Regras
- Nunca marque `verificado` sem veredito do `verificador` (ou confirmação explícita do usuário, se `comUsuario`).
- Tarefa maior que o estimado → pare e peça ao `arquiteto` para replanejar só aquele trecho.
- Sem commit/push sem o usuário pedir (no modo autônomo: commit local por tarefa verificada, nunca push).
