## Convenções do tipo: Google Apps Script (Web App + Planilhas, clasp)
- Funções auxiliares terminam em `_` (privadas). Sem `_` são chamáveis por `google.script.run`, inclusive no Web App anônimo: só `doGet` e as funções de dados ficam públicas.
- Somente leitura: `SpreadsheetApp.openById` exige escopo de escrita; use o serviço avançado Sheets com `spreadsheets.readonly`.
- Escopos no `appsscript.json`: mudou escopo → o dono autoriza antes da implantação, senão o Web App público cai.
- Lógica de cálculo em arquivo puro, testável no Node (`npm test`), sem APIs do Google; `Code.js` só faz leitura/escrita.
- Datas da planilha: converta com o fuso da planilha (`Utilities.formatDate`); filtro de data valida datas inexistentes.
- Cache (`CacheService`): a chave inclui a versão do cálculo.
- Gatilhos: `atHour(h)` dispara em qualquer minuto da hora; use `nearMinute` e confira a janela de horário no código.
- Publicação: `npx clasp push --force` (sem `--force` o manifesto pode não subir); reimplante com `npx clasp deploy -i <id>` para manter a URL (ID real em `npx clasp deployments`). Publicar é tarefa do usuário ou com confirmação.
- Dados reais (nomes, valores, listas de pessoas) em Script Properties ou `dados/` (fora do git), nunca no código.
- Conferência real: abrir o Web App publicado (inclusive sem login, no celular) e comparar um total com a planilha.

