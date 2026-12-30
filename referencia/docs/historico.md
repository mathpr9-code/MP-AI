# Histórico

Passos concluídos, com data e prova. O que sai do AGENTS.md e do CLAUDE.md vem para cá, não para o lixo.

| Data | Passo | O que foi feito | Prova |
|---|---|---|---|
| 04/12/2026 | ref-01 | Máquina de estados, faixas, fronteiras F3 a F9 e travas T1 a T4 | pytest verde; `bash .claude/hooks/prova.sh` |
| 08/12/2026 | ref-02 | Instruções em três camadas; T4 confere imports, linhas, regras por caminho, mapa e plano | `python scripts/conferir_instrucoes.py`; pytest verde |
| 30/12/2026 | ref-04 | Investigar: quando a fonte tem dado do assunto mas não o atributo pedido, o assunto vai para a equipe (antes seguia para o check de fechamento) | caso ERR-0047 vermelho antes e verde depois; suíte de erros verde |
| 30/12/2026 | ref-05 | Modelo de dados de exemplo com leitura por atributo; testes de alcance e de restrições; fato com data de atualização e prazo; registro de cada rodada de teste; `scripts/auditar.py` e critérios escritos; `scripts/conferir_arvore.py`; plano substituído recusado; framework no projeto com versão; início da sessão avisa quando o ambiente não bate com o `requirements.txt` | 94 testes verdes com as versões do `requirements.txt`; prova de bloqueio com 161 casos; `python scripts/auditar.py` |
