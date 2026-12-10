---
name: verificar
description: "Verifica se o trabalho feito realmente funciona: confere critérios do plano ou a mudança atual (git diff) com evidência, usando o agente verificador e, opcionalmente, uma segunda opinião de outro modelo (Codex/ChatGPT, Gemini, Copilot). Use quando o usuário pedir para verificar, revisar, validar, testar ou conferir uma entrega."
---

# Verificar

## 1. Definir o alvo
- Plano: tarefas com `status: "feito"` em `plano/plano.json` (ou as que o usuário indicar), inclusive as feitas pelo dsh (`motor: "dsh"`; a evidência que ele deixou em `notas` é ponto de partida, não prova).
- Sem plano: a mudança atual (`git diff` + arquivos novos) e o objetivo que o usuário descreveu.
- Regras de negócio e critérios da funcionalidade: `PRD.md` (o verificador confere contra ele, não contra a memória da conversa).

## 2. Verificação principal
Delegue ao agente `verificador` com: o que deveria acontecer (critérios), arquivos alterados e comandos de verificação conhecidos (testes, build, scripts).
- **Revisão de entrega** (padrão desta skill): `verificador` no modelo dele (**opus**), sobre o conjunto das mudanças.
- **Checagem rápida** de uma tarefa pequena: `verificador` com `model: haiku`, `effort: low`.
- Problema encontrado e causa não óbvia → ofereça o `depurador`.

## 3. Segunda opinião (quando valer o custo)
O revisor fixo da equipe é o **Copilot** (`consultar-modelos --para copilot`, agente `ai-kit-revisor`): use-o sempre na revisão de entrega. Outros modelos (Codex, Gemini) só se o usuário pedir. Use também `/ai-kit:consultar-modelos` com outro modelo se: a mudança for G ou de risco alto, o verificador marcou itens como NÃO VERIFICADO, ou o usuário pedir. Peça ao outro modelo uma **revisão independente** (não mostre a conclusão do verificador, para não enviesar).

## 4. Consolidar
```
Resultado: APROVADO | REPROVADO | INCOMPLETO
Por critério/tarefa: <status + evidência>
Problemas (gravidade, arquivo:linha, cenário)
Divergências entre modelos (se houve consulta)
Não verificado: <lista e por quê>
```
Atualize `plano/plano.json` (`verificado`/`falhou`/`aguardando-usuario`, conforme o contrato da skill `planejar`) e `plano/progresso.md`, se houver plano. Se a mudança toca o ambiente real (Apps Script, banco, deploy), liste a conferência que só o usuário pode fazer — teste local não a substitui. Não corrija nada sem o usuário pedir — ofereça a correção.
