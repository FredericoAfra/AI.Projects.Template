---
name: retomar
description: "Retoma o trabalho de uma sessão anterior sem o usuário precisar descrever o que fazer: lê plano, progresso e git, mostra onde parou e oferece as próximas ações para escolher. Com 'fim', registra a passagem de bastão no fim do dia. Use quando o usuário disser continuar, retomar, voltar ao trabalho, onde paramos, o que falta, bom dia, ou abrir a sessão sem pedido claro; e 'fim'/'encerrar o dia' para fechar."
argument-hint: "[fim]"
allowed-tools: Bash(python "${CLAUDE_SKILL_DIR}/scripts/estado.py" *)
---

# Retomar

O usuário **não precisa saber o que pedir**: você descobre pelo estado do projeto e oferece opções. Não leia arquivos inteiros; o script já resume.

## Início (sem argumento)
1. Rode `python "${CLAUDE_SKILL_DIR}/scripts/estado.py"`. Se apontar um arquivo `plano/amanha-*.md` ou relatório recente citado no progresso, leia só ele.
2. Mostre **Onde paramos** em até 8 linhas:
   - última coisa feita (data + uma frase);
   - o que ficou pela metade (tarefas `feito`, arquivos sem commit, "não verificado" da última entrada);
   - o que espera o usuário (`aguardando-usuario`, `comUsuario`, conferências no ambiente real);
   - próximas tarefas prontas do Claude (id, título, tamanho) e quantas estão com o dsh (prontas para ele ou feitas por ele, esperando verificação).
   Avise se a branch atual difere da do plano ou se há status fora do contrato.
3. Pergunte com **AskUserQuestion** (2–4 opções, a recomendada primeiro), montadas a partir do estado. Exemplos:
   - **Continuar o plano** — executar T07 e T08 (prontas) e verificar o que o dsh fez → skill `executar`.
   - **Fechar o que ficou aberto** — verificar/commitar o trabalho sem commit → skill `verificar`.
   - **Fazer o que espera você** — listar os passos (SQL, publicação, conferência real) e registrar o resultado.
   - **Outra coisa** — o usuário descreve; siga a skill `fazer`.
   Sem plano: ofereça "planejar a partir do que existe" (`planejar`) ou "pedido avulso" (`fazer`).
4. Siga a opção escolhida. Nada de código antes da escolha.

## Fim do dia (`/ai-kit:retomar fim`)
1. Rode o script e veja o que mudou nesta sessão (`git status`, `git log` desde a última entrada do progresso).
2. Atualize `plano/plano.json` (status e `notas` honestos: o que não terminou fica `pendente` com o ponto exato onde parou).
3. Acrescente em `plano/progresso.md`:
   ```
   ## <data hora> — Fim da sessão
   - Feito: ...
   - Parou em: <tarefa, arquivo, o que falta exatamente>
   - Não verificado: ...
   - Esperando o usuário: ...
   - Próximo passo recomendado: <uma ação concreta>
   ```
4. Pergunte se deve commitar (não faça sem o "sim").

## Armadilhas
- Não confie só nas notas: se o progresso diz "feito" mas o git não tem o commit ou há arquivos soltos, diga.
- Uma opção = uma ação concreta, não "continuar trabalhando".
