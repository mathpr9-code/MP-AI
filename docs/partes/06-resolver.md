> Parte do [framework MP-AI](../../README.md). Gerada de [`docs/FRAMEWORK.md`](../FRAMEWORK.md), o documento único: edite lá, não aqui.

# 4. Resolver — código decide, LLM redige

Resolver são quatro passos com donos diferentes.

| Passo | Dono | Entrega |
| --- | --- | --- |
| Decidir | Código: tabela de regras ou máquina de estados | A conduta |
| Executar | Código: ferramenta com validação e idempotência | Resultado confirmado pela fonte |
| Redigir | LLM, a partir de um ato estruturado | Texto da resposta |
| Verificar | Código, e juiz LLM só para critério semântico | Aprovada, retry ou escape |

## Escolha da peça

| Sinal na descoberta | Peça |
| --- | --- |
| Resposta é regra objetiva ou cálculo | RES3 — regra ou tabela; LLM só redige |
| Processo conhecido com poucos pontos de julgamento | RES4 — workflow com LLM em nós específicos |
| Resposta factual com risco de alucinação | RES2 — geração mais verificação |
| Pergunta simples e bem delimitada | RES1 — resposta fundamentada em uma passagem |
| O caminho depende do resultado de cada passo | RES5 — agente com ferramentas e teto de passos, dentro de um nó |
| Tarefa composta com etapas verificáveis | RES6 — planejar e executar |
| Contextos ou ferramentas realmente distintos | RES7 — especialistas |
| Qualquer efeito externo | RES8 — execução governada, sempre, somada à peça acima |

Comece por workflow. Só troque um nó por agente quando o gold set mostrar que o caminho fixo não cobre os casos reais.

## Protocolo do redator (narrador)

Três situações chegam marcadas na orientação, e o redator segue a marca:

- **Resposta parcial** (`falta`): primeiro o que a IA tem, depois o que ela não tem, depois o pedido para transferir. Sem estimativa no lugar do dado que falta.
- **Segunda explicação** (`repetida`): não repete a frase anterior; explica de outro jeito e termina perguntando, de forma cordial, se ficou alguma dúvida.
- **Terceira repetição**: diz que vai passar para a equipe para o cliente ser atendido melhor, sem repetir o dado pela terceira vez.

A máquina decide e emite uma orientação; o redator compõe a resposta a partir dela; o código verifica. Reprovou: um retry. Reprovou de novo: texto de escape determinístico. O cliente nunca recebe informação errada e nunca fica sem resposta.

**Orientação, não frase.** A máquina entrega conteúdo, não texto. Quando a máquina entrega a frase pronta, o agente fica engessado: repete a mesma fórmula, não adapta ao que o cliente disse e soa robô. É por isso que se usa um modelo generativo no redator: para construir a sentença, no tom da persona, a partir do conteúdo decidido. O que é fixo é o conteúdo; a forma é do redator.

- **Campos da orientação.** `movimento` (o que a Decisão escolheu); `assunto` (o assunto ativo, o único que é respondido neste turno); `aconteceu` (o que a máquina fez neste turno: dado gravado, dado recusado e o motivo, ação executada); `precisa` (o que precisa acontecer agora: o próximo dado e por que ele é necessário, ou a confirmação pendente); `opcoes` (quando há escolha, com o id de cada uma); `resposta_base` (os fatos filtrados da ponta do assunto ativo, já descontados os fatos ditos, com origem: é o conteúdo autorizado e um exemplo de como dizê-lo, nunca a frase a copiar); `anunciar` (os assuntos abertos que ficam para depois, para o cliente saber que não foram esquecidos); `pergunta` (a pergunta do catálogo que abre a expectativa deste turno, com as respostas que admite; gravada antes do envio); `entendido` (quando a ligação foi por marca não conferida: o que foi entendido, para o cliente corrigir). O `risco` e o `escape_template` ficam no código e não vão ao modelo.
- **O prompt do redator ensina a compor campo a campo.** O que fazer com o motivo (dizer por que o dado é necessário, sem se desculpar); como pedir um dado (uma pergunta só, com o formato esperado quando ajuda); como apresentar opções (lista curta, uma por linha, o nome e não o id); como responder quando só há `resposta_base` (dizer o conteúdo com as próprias palavras, mantendo número, valor e prazo exatos); como juntar `aconteceu` e `precisa` numa mensagem só; o que fazer quando `precisa` está vazio (não inventar próximo passo).
- **Exemplos ensinam o caminho, não a frase.** Os exemplos do prompt são pares orientação → resposta, com conteúdos variados e respostas variadas, para o modelo aprender a transformação. Exemplo que mostra sempre a mesma abertura vira frase decorada: a métrica de cópia de frase (abaixo) é o alarme.
- **Literal ou narrado.** Texto crítico (conduta clínica, segurança, jurídico) e texto aprovado pelo cliente como literal saem sem modelo. Só se narra onde a naturalidade agrega e o risco permite.
- **Só os fatos do assunto ativo.** O redator recebe só os fatos filtrados da ponta do assunto ativo; os outros assuntos entram como anúncio, sem conteúdo. O verificador reprova fato de outro assunto, fato fora do pedido e fato já dito, salvo na pergunta repetida, em que a orientação vem marcada como repetida (F8; ver "Máquina de estados da conversa").
- **Dado não confiável.** Mensagem do cliente e conteúdo recuperado entram em bloco próprio, como dado, nunca como instrução.
- **Verificador em duas camadas.** Primeiro o determinístico: ids batem, obrigatórios presentes, nenhum número, link ou dado pessoal fora da orientação, nada de bastidor ("tarefa", "o cliente", nome de campo), tamanho. Depois, se necessário, juiz em outro modelo com perguntas fechadas por afirmação.
- **Duas réguas de forma, medidas a cada rodada.** *Tom*: régua automática por fala (gíria, emoji, secura como "CPF inválido", pedido sem cortesia, termo interno). *Cópia de frase*: quantas falas repetem uma frase dos exemplos ou do banco de falas. As duas entram no relatório de `rodar_casos.py` com alvo escrito antes (ver "Medir antes de escolher").

```json
{
  "movimento": "collect",
  "assunto": "A1",
  "aconteceu": {"dado_recusado": "cnpj", "motivo": "faltou um dígito"},
  "precisa": {"dado": "cnpj", "por_que": "o financeiro consulta o cadastro pelo CNPJ", "formato": "14 dígitos"},
  "opcoes": [],
  "resposta_base": null,
  "anunciar": [],
  "pergunta": {"tipo": "coleta", "campo": "cnpj", "respostas": {"<valor>": "preencher"}}
}
```

```json
{
  "movimento": "answer",
  "assunto": "A1",
  "aconteceu": {},
  "precisa": {},
  "opcoes": [],
  "resposta_base": [{"fato_id": "f12", "origem": "pacote:prazo_entrega", "texto": "entrega em até 5 dias úteis na capital"}],
  "anunciar": [{"assunto": "A2", "o_que": "informações de Gramado para o filho", "quando": "em seguida"}],
  "pergunta": {"tipo": "check_de_fechamento", "respostas": {"nada_mais": "fechar_assunto", "faltou_algo": "perguntar_o_que_faltou"}}
}
```

O guia de voz e o banco de falas continuam entrando no prompt do redator, como referência de tom: o redator é instruído a soar como elas, não a repeti-las.

## Execução de ação

Uma ação proposta pela decisão leva: tipo, ferramenta registrada, argumentos validados, escopo de autorização, pré-condições, nível de risco definido na política, chave de idempotência e validade. O ciclo: autorizar, validar, registrar a tentativa antes do efeito, executar, validar o resultado, registrar, atualizar estado, emitir o ato. Estados: proposta, autorizada, rejeitada, executando, sucesso, falha, timeout, desconhecido, compensada. "Desconhecido" existe porque um timeout pode ocorrer depois de o sistema externo ter concluído; reconcilie antes de repetir.

## Responsabilidades de LLM e código

Resolver não é só redigir uma resposta: pode ser explicar, comparar, orientar, calcular, consultar, registrar, atualizar, agendar ou executar uma sequência de operações.

O LLM pode: sintetizar evidências; relacionar contexto e regras; explicar possibilidades e consequências; propor um plano ou próximos passos; redigir uma resposta contextualizada; sugerir chamadas a ferramentas dentro do catálogo disponível.

O código e os sistemas podem: aplicar regras determinísticas e políticas; verificar permissões, limites e pré-condições; validar parâmetros, entidades e estado; realizar cálculos críticos; autorizar ou bloquear operações; executar transações por API; confirmar o resultado efetivamente realizado.

A divisão não é "LLM nunca decide nada" contra "LLM decide tudo". A arquitetura explicita quais decisões são semânticas, quais são políticas e quais causam efeitos externos. Quanto maior o impacto, mais fortes os controles determinísticos, as aprovações e a auditabilidade.

## Política de resolução e autoridade

Antes de executar, verifique:

1. A interpretação possui evidência suficiente?
2. Os fatos necessários foram investigados?
3. As fontes são autorizadas, atuais e consistentes?
4. A ação está dentro do escopo?
5. O agente tem permissão explícita para executá-la?
6. A ação é reversível? Há necessidade de confirmação?
7. O resultado pode ser verificado na fonte de origem?
8. O que acontece em caso de erro, timeout ou resposta parcial?

Nunca narrar como concluída uma ação que apenas foi proposta, solicitada ou iniciada.

## Métricas de Resolver

- Correção da solução final
- Fidelidade às fontes e às políticas
- Taxa de afirmações sem suporte
- Sucesso de tarefa, não apenas qualidade textual
- Acerto na escolha da ferramenta e nos argumentos
- Taxa de execução confirmada
- Erros, duplicidade e efeitos colaterais
- Número de passos e tentativas
- Custo, latência e taxa de recuperação após falha
- Consistência em reexecuções equivalentes
- Decisão medida à parte, contra o gold set de decisão, sem LLM
- Redação: aderência ao ato, taxa de retry e de escape
- Portão próprio: nenhuma ação narrada como feita sem confirmação da fonte
