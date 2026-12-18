# Fase 2 — Caos

**Status:** a fazer

## Conceitos

### Injeção de falhas
Em vez de esperar um incidente real, provocamos falhas controladas: pico de CPU, *memory leak* (rampa lenta), latência artificial, rajada de erros 5xx.

### Ground truth
Cada injeção é registrada em `events.jsonl` com tipo, início e fim. Esse log é a fonte dos **labels** da fase 3. Saber exatamente quando a falha começou e terminou é o que torna o aprendizado supervisionado possível.

## O que vamos construir

- Fault injector em Python com log de eventos estruturado.
- Painéis no Grafana onde as anomalias aparecem.

## Aprendizados

_(preenchido ao final da fase)_
