# Fase 1 — Infra e observabilidade

**Status:** em andamento (passos 1-4 prontos; falta fechar os aprendizados)

## Conceitos

### Observabilidade e métricas
Métricas são medições numéricas amostradas ao longo do tempo (uma *série temporal*). Elas respondem "o que está acontecendo?", e são a matéria-prima do nosso dataset.

### Prometheus: modelo *pull*
O Prometheus **busca** (`scrape`) as métricas expostas em `/metrics` por cada alvo, em intervalo fixo (ex.: 15s). Cada série é identificada por um nome + **labels** (`http_requests_total{route="/", status="200"}`).

!!! warning "Cardinalidade"
    Cada combinação única de labels vira uma série nova. Labels com valores ilimitados (user id, request id) explodem a memória do Prometheus.

### Tipos de métrica

| Tipo | Uso | Exemplo |
|---|---|---|
| Counter | Só cresce; use `rate()` | total de requests |
| Gauge | Sobe e desce | requests em andamento |
| Histogram | Distribuição em buckets; use `histogram_quantile()` | latência |

### Golden signals
Latência, tráfego, erros e saturação. São os sinais que o app de teste vai expor e que as features do modelo vão derivar.

## O que vamos construir

- `docker-compose` com Prometheus, Grafana, app FastAPI instrumentado e load generator (Locust).
- Padrão de tráfego com ciclo diário simulado, para existir um "normal" com estrutura.

## Passo a passo

1. **Prometheus sozinho** (`localhost:9090`): Status → Targets mostra o scrape acontecendo; `up` vale 1 quando o alvo respondeu; `rate(counter[1m])` transforma "total acumulado" em "por segundo".
2. **Grafana** (`localhost:3000`): só consulta o Prometheus. O datasource é *provisionado* por arquivo versionado, não por clique na UI. Dentro da rede do compose, o Prometheus é `prometheus:9090` (e não `localhost`, que seria o próprio container do Grafana).
3. **App alvo instrumentado**: expõe os golden signals em `/metrics`.
4. **Locust**: gera o tráfego com ciclo diário simulado.

## Perguntas pra fixar

??? question "Se você escolhesse 3-4 métricas para saber se uma API está saudável, quais seriam?"
    Os **quatro golden signals**, e como cada um vira métrica Prometheus:

    | Sinal | Pergunta | Métrica |
    |---|---|---|
    | Latência | Está lenta? | `http_request_duration_seconds` (histogram) → `histogram_quantile(0.95, ...)` |
    | Tráfego | Quanta demanda? | `http_requests_total` (counter) → `rate(...)` |
    | Erros | Está falhando? | `http_requests_total{status=~"5.."}` dividido pelo total |
    | Saturação | Está perto do limite? | `process_cpu_seconds_total`, `process_resident_memory_bytes`, `http_requests_in_progress` |

    Detalhe: saturação é o sinal que costuma "avisar antes" (CPU e memória sobem antes de a latência e os erros estourarem), e por isso é ótimo como feature para o modelo.

??? question "O que acontece com o Prometheus se um label de métrica for o ID do usuário numa app com 1 milhão de usuários?"
    Cada combinação única de labels cria **uma série temporal nova**, e cada série custa memória (índice e buffer em memória) e disco.

    - `handler` × `code`: dezenas de séries. Barato.
    - `user_id`: **1 milhão de séries por métrica**, e isso multiplica pelos outros labels. O Prometheus estoura memória, as queries ficam lentas e o servidor pode cair.

    **Regra prática:** label só aceita valores de um conjunto pequeno e conhecido (rota, método, status). Identificadores de alta variação (user id, request id, IP) vão para logs ou traces.

??? question "Por que o datasource do Grafana usa `prometheus:9090` e não `localhost:9090`?"
    Dentro do container do Grafana, `localhost` é o próprio Grafana. Na rede do docker compose, o **nome do serviço** funciona como DNS interno, então `prometheus` resolve para o container do Prometheus. Erro clássico de quem está começando.

??? question "Por que o app registra a latência num histogram e não numa média (gauge)?"
    Média esconde a cauda. Se 99% das requests levam 20ms e 1% leva 5s, a média parece aceitável, mas 1 em cada 100 usuários sofre. O histogram guarda a *distribuição* em buckets, e `histogram_quantile(0.95, ...)` calcula percentis (p95, p99) em qualquer janela. Além disso, histograms podem ser agregados entre várias instâncias; médias não.

??? question "Uma requisição para `/nao-existe` apareceu com `route=\"unmatched\"`. Por quê?"
    Se o label `route` usasse a URL crua, um scanner batendo em milhares de caminhos diferentes criaria milhares de séries (explosão de cardinalidade). O middleware usa o *template* da rota (`/items/{item_id}`) e, quando nenhuma rota casa, cai num valor fixo `unmatched`. O número de valores possíveis do label fica limitado.

??? question "O painel de erros ficou vazio, sem nenhum erro. Por que, e como corrigir?"
    O Prometheus só cria uma série quando o primeiro valor aparece. Enquanto nenhum request devolveu 5xx, a série `status="500"` **não existe**, e "série ausente" é diferente de "série com valor 0". Dividir por algo inexistente também resulta em vazio.

    Correção: `sum(rate(...5xx...)) or vector(0)`, que substitui o vazio por 0. Isso importa para o ML: ao montar o dataset, ausência de série vira `NaN` e precisa de uma decisão consciente (preencher com 0? descartar?).

## Aprendizados

_(preenchido ao final da fase)_
