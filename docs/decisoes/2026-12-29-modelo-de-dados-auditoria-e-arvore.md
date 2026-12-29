# Modelo de dados, teste com conversas reais, auditoria antes do deploy e árvore única

**Data:** 29/12/2026
**Quem decidiu:** Matheus Pereira Ribeiro

## Decisão

1. **Modelo de dados é passo da Etapa 0.** Depois do mapa de dados (que diz de onde vem cada fato), o projeto desenha
   e cria no banco a árvore do cliente: quem é o dono de cada informação, o que fica debaixo dele, onde mora cada
   fato (uma vez só, preço incluído) e como ele chega à IA. O framework dá o método; cada cliente tem a sua árvore.
2. **O modelo de dados é a base da árvore do Investigar.** A ponta de um assunto fecha com um fato lido do modelo,
   pelo atributo pedido. A `fonte` do pacote do cliente deixa de ser um nome e passa a ser um endereço no modelo.
3. **Teste de alcance.** Antes do deploy, um teste confere que todo assunto que a IA deve responder tem caminho até
   o dado. Dado que falta aparece no teste, não em produção.
4. **Cliente com conversas é testado com elas.** Havendo conversas reais, o replay sobre elas é obrigatório antes do
   deploy. Sem conversas, vale o que o framework já define (gold set elevado).
5. **Todo teste é auditado.** Cada rodada deixa registro: commit, base usada, casos lidos, rodados e pulados,
   divergências. Rodada sem registro não conta.
6. **Auditoria antes do deploy, em um comando só.** Além do `bandit`: dependências sem vulnerabilidade conhecida
   (`pip-audit`), bibliotecas instaladas iguais ao `requirements.txt` e compatíveis entre si (`pip check`), `ruff`,
   suíte de erros inteira, conferências do passo e das instruções, prova de bloqueio e o registro da rodada. No
   deploy, o `bandit` barra severidade média e alta; no commit continua barrando só a alta. O go-live exige o
   registro dessa auditoria.
7. **Árvore de pastas única.** A mesma no texto do framework e na referência, com lugar para o modelo de dados e as
   migrações, e um teste que recusa o que estiver fora dela.
8. **Vale para IA e para chatbot.** O Framework Chatbot recebe o pedido correspondente.

## Por quê

Em projeto em andamento, grande parte dos erros vinha de dois pontos anteriores a qualquer prompt: a IA não alcançava
toda a informação do cliente, e a informação estava desorganizada no banco. O framework já tinha o inventário das
fontes e a árvore do Investigar, mas não o que liga os dois. Teste feito com conversas reais é mais fiel ao que vai
acontecer em produção, e teste sem registro não prova nada. Código limpo, sem remendo e auditado antes de publicar é
condição de entrega, e pasta fora do padrão é onde o remendo se esconde.

## O que muda

Plano em `docs/plans/2026-12-29-modelo-de-dados-auditoria-e-arvore.md`. Nada no framework muda antes de o plano ser
aprovado.

## Fontes consultadas em 29/12/2026

- [pip-audit](https://pypi.org/project/pip-audit/), PyPA — audita ambientes e arquivos de requirements contra a
  Python Packaging Advisory Database; sai com código 1 quando encontra vulnerabilidade conhecida
- [pip check](https://pip.pypa.io/en/latest/cli/pip_check/), pip — confere se os pacotes instalados têm dependências
  compatíveis; sai com código 1 quando falta pacote ou a versão é incompatível
- Bandit, PyCQA — ajuda do próprio comando, versão 1.9.4: `-ll` relata severidade média ou maior, `-lll` só a alta
