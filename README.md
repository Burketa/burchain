# burchain

A **burchain** é a corrente (o registro público) da **burcoin**. A burcoin é a moeda e a carteira; a burchain é o livro onde ficam todas as carteiras, doações e transferências. Só leitura.

> **Aviso:** o nome da carteira e o motivo que você escreve numa transação ficam **públicos para sempre** e **não podem ser apagados**. As mensagens do pombo-correio **não** entram na corrente.

## Como conferir (1 minuto, sem instalar nada)

```
python3 verifica.py
```

Precisa só do Python 3.8 ou mais novo. O script refaz cada hash, confere o encadeamento e cada assinatura (Ed25519) sozinho, sem confiar em ninguém. Se aparecer `OK`, a corrente é a oficial e nenhum bloco foi editado, apagado, reordenado ou inventado. Se aparecer `FALHOU`, ele diz qual bloco.

## A gênese oficial

Uma corrente só é a oficial se começar por esta gênese. Compare:

| | |
|---|---|
| Hash do bloco 0 | `c3c523fa3b2ace7730a9aab719629dc0edbb1f72651972aee0373278150c5942` |
| Chave pública do rei (`burca`) | `cXYUSKq8J7nt8yGhyN63iGCrdVuzpBUzv5TKo7t7SSo=` |
| Data | 2026-11-24 |

Qualquer pessoa consegue montar uma corrente que "parece" a burchain com outra gênese e outro rei. O `verifica.py` já recusa essas, mas se você receber a corrente de outro lugar, confira o hash acima.

## O que tem aqui

- `chain.jsonl`: um bloco por linha (JSON). Cada bloco tem `n` (posição), `prev` (hash do anterior), `ts` (data e hora UTC), `tipo`, `dados`, `assinante`, `hash` e `sig` (assinatura).
- `verifica.py`: o verificador.

Só há **chaves públicas e assinaturas**. Não há senha, chave privada, e-mail nem qualquer dado pessoal. Os nomes são apelidos de carteira. Valores, datas e motivos das transações são públicos de propósito.

O bloco 0 (a gênese) traz um campo antigo `rede` com o nome que a corrente tinha no começo. Ele está assinado e não pode mudar sem quebrar toda a corrente, então fica como está.

## Cuidado com nomes parecidos

Qualquer pessoa cria uma carteira com nome parecido com outra (por exemplo `burcaa`). Antes de confiar numa carteira, confira o nome exato e o bloco em que ela nasceu.

## O que o verificador não faz

Ele prova a integridade e a autoria dos blocos. Ele não recalcula saldos: as regras da economia (impostos, cofre, folha) rodam no app da burcoin.
