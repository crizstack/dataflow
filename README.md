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

Adicionar agendamento, dashboard e uma fonte PostgreSQL.

## Exportar para planilha

```sh
python pipeline.py example.csv --db :memory: --export reports/lote-01
```

O exemplo usa um banco temporário para facilitar a reprodução. Omita `--db :memory:` para manter a base local. Escolha uma pasta nova por lote. A importação é confirmada antes da exportação.

| Arquivo | Conteúdo |
| --- | --- |
| vendas_diarias.csv | Total de toda a base por data, em centavos |
| rejeicoes.csv | Número da linha e motivo de cada rejeição do lote atual |

O exemplo gera 13700 centavos e rejeita as linhas 5 e 6. Uma repetição idêntica não entra nas rejeições. Valores devem usar somente dígitos, sem separadores.
