# DataFlow

Importador de vendas CSV com validação, detecção de conflitos e totais diários.

Versão inicial para demonstração local com dados fictícios. Requer Python 3.11+.

## Executar

```sh
python pipeline.py example.csv
```

Na primeira execução, duas vendas somam R$ 137,00. Uma linha repetida é ignorada e duas são rejeitadas. Reprocessar o arquivo mantém o mesmo total.

## Como funciona

CSV UTF-8 → validação → SQLite (sales.db) → resumo JSON. O cabeçalho deve ser id,data,centavos. Use data ISO e valor inteiro positivo. Os totais abrangem todo o banco. IDs conflitantes preservam a venda original.

## Verificar

```sh
python -m unittest -v
```

## Próxima etapa

Adicionar exportação de erros, agendamento, dashboard e uma fonte PostgreSQL.
