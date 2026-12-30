# Gold set e registro de replay — formato de partida

Estrutura, não regra: cada agente tem o seu gold set, o seu tamanho e os seus campos. O que fica igual é o que o
núcleo lê (`mp_agent/medicao.py`), para que `scripts/medir_traducao.py` e `scripts/replay.py` sirvam a qualquer agente.

## Item do gold set (`docs/evals/gold/*.yaml`, um arquivo por conversa ou por lote)

```yaml
- id: G-0001
  mensagem: "quero agendar uma limpeza na sexta de manhã"
  ultima_fala: null                 # a fala que o agente tinha enviado antes; vai ao extrator
  expectativa: null                 # tipo do catálogo da pergunta que estava aberta, se havia
  traducao_esperada:                # o que um humano marcou: trechos literais, ato, menções
    - {id: i1, texto: "quero agendar uma limpeza na sexta de manhã", ato: pedido, mencoes: [limpeza, sexta, manhã]}
  ligacao_esperada: {i1: agendar}   # trecho -> alvo (tipo de assunto, assunto aberto ou expectativa)
```

Desenvolvimento, regressão e holdout em pastas separadas, por conversa (regra 7). O que foi exemplo de prompt não mede.

## Registro de replay (`*.jsonl`, uma linha por fala, na ordem da conversa)

```json
{"conversa": "c1", "autor": "cliente", "mensagem": "quero agendar uma limpeza", "traducao": [{"id": "i1", "texto": "quero agendar uma limpeza", "ato": "pedido", "mencoes": ["limpeza"]}], "apontamentos": [], "movimento": "collect", "assunto": "A1"}
{"conversa": "c1", "autor": "agente", "mensagem": "Para qual dia?", "pergunta": "coleta", "assunto": "A1"}
```

`movimento` é o que o agente fez na época; o replay compara com o que o núcleo novo faria. Fala de pessoa ou do
agente antigo (`autor` diferente de `cliente`) só reabre a expectativa; não passa pelo núcleo.

## Registro da rodada (`docs/evals/rodadas/*.json`)

Toda rodada, de medição ou de replay, grava o seu registro. É ele que torna o teste auditável: rodada sem registro
não conta.

| Campo | O que diz |
|---|---|
| `tipo` | `traducao` ou `replay` |
| `commit` | O commit do código que rodou |
| `base` | Nome, quantidade de arquivos e resumo (SHA-256) da base usada |
| `lidos`, `rodados`, `pulados` | Quantos casos a base tinha, quantos foram comparados e quais ficaram de fora, com o motivo |
| `aprovado` | No replay: verdadeiro só sem turno pulado e sem divergência |
| `divergencias` | No replay: conversa, turno, movimento da época e movimento de agora |

As conversas reais do cliente ficam fora do repositório público. O caminho delas, o pacote e a fonte vão no campo
`replay` do `docs/plano-ativo.json`; cliente sem conversas declara `"replay": null`.

## Para onde vai o resultado

`medir()` devolve a rodada: acerto exato, acerto por trecho e estabilidade em N passagens. A rodada vai para
`docs/evals/rodadas/AAAA-MM-DD-<modelo>.json` e, no Langfuse, como experimento sobre o dataset do agente (seção
"Implementação do Langfuse" do framework). A escolha de modelo ou prompt que sair daí vira ADR.
