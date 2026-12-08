---
paths:
  - "tests/**"
---

# Testes e suíte de erros

- Todo erro vira caso em `tests/error_suite/cases/` (um YAML por caso, com a saída real do modelo) antes da correção.
  O caso falha antes e passa depois, com todos os outros verdes.
- Corrige-se a máquina, o verificador ou a tabela, nunca a expectativa para o teste passar.
- Gold set: desenvolvimento, regressão e holdout separados por conversa; o holdout não é aberto para ajustar prompt.
- Teste que falhou: `python -m pytest <teste> -x -l --tb=long`; relate o arquivo, a linha do ponto de parada e as
  variáveis a conferir. A depuração passo a passo é do Matheus (VS Code, debugpy, `.vscode/launch.json`).
- Nenhum `breakpoint()` ou `pdb` fica no código.
- `tests/test_arquitetura.py` é a T4: só o Matheus afrouxa um teste de lá.
