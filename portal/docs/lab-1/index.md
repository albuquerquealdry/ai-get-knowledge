# Laboratório 1 — Detecção de anomalias em métricas de infra

## Objetivo

Construir, localmente, um mini-ambiente de observabilidade com falhas injetadas de propósito e usar os dados coletados para treinar e comparar dois tipos de modelo de detecção de anomalias:

- **Supervisionado** (Random Forest): aprende com exemplos rotulados de "normal" e "anômalo".
- **Não supervisionado** (Isolation Forest): aprende o que é "normal" e estranha o que foge disso, sem labels.

## Arquitetura

```mermaid
flowchart LR
    LG[Load generator] --> APP[App de teste]
    FI[Fault injector] --> APP
    APP -- /metrics --> PROM[Prometheus]
    PROM --> GRAF[Grafana]
    FI -- events.jsonl --> PIPE
    PROM -- query_range --> PIPE[Pipeline Python]
    PIPE --> ML[Treino e avaliação]
    ML --> SERV[Serviço de inferência]
    SERV -- anomaly_score --> PROM
```

## Fases

| # | Fase | Entregável visível |
|---|---|---|
| 1 | [Infra e observabilidade](fase-1-infra.md) | Métricas normais no Grafana |
| 2 | [Caos](fase-2-caos.md) | Anomalias visíveis no Grafana |
| 3 | [Pipeline de dados](fase-3-pipeline.md) | Dataset rotulado em Parquet |
| 4 | [Machine Learning](fase-4-ml.md) | Comparação supervisionado vs não supervisionado |
| 5 | [Operacionalização](fase-5-operacionalizacao.md) | `anomaly_score` no Grafana |

!!! note "Sobre o realismo"
    Os dados vêm de um ambiente pequeno e controlado. O objetivo é entender o **processo** (coleta, transformação, labeling, avaliação), não produzir um modelo de produção.

!!! tip "Onde o esforço realmente está"
    Em ML aplicado a infra, algo como 70-80% do trabalho é coleta, limpeza, features e labeling. O treino em si é a parte curta.
