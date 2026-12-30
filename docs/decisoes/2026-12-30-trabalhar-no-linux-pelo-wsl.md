# Trabalhar no Linux: no Windows, pelo WSL

**Data:** 30/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro
**Vale para:** todo projeto de agente e de chatbot construído com o framework.

## Decisão

O padrão de trabalho nos projetos é o Linux. Em máquina Windows, o projeto é aberto e os comandos rodam dentro do
WSL, não no PowerShell.

## Por quê

As travas, os scripts e a auditoria são escritos e verificados no Linux. O defeito da trava achado na instalação
de 28/12 só aparecia no PowerShell. Com um ambiente só, o que foi verificado é o que roda no projeto.

## O que muda

- A instrução de instalação e de ambiente entra no `docs/FRAMEWORK.md` (Repositório e Setup) e no modelo
  `referencia/AGENTS.md` na Fase 4 do plano `docs/plans/2026-12-30-base-documentada-dados-auditoria-e-arvore.md`,
  com a fonte oficial do WSL consultada na hora.
- A cobertura de PowerShell que a trava já tem continua: ela não é retirada por esta decisão.
