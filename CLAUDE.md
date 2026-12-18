# ai-get-knowledge

Plataforma de laboratórios (estilo IDP) para aprender IA aplicada a infraestrutura, construída de forma agêntica. O usuário quer **entender** o que está sendo feito, não só ver pronto.

## Estrutura

- `platform/`: infraestrutura reutilizável (observabilidade, compose). Labs rodam em cima dela.
- `labs/<lab>/`: cada laboratório (apps, pipeline, ml, notebooks).
- `portal/`: MkDocs Material. Cada fase de cada lab tem uma página de conceitos.
- `catalog/`: `catalog-info.yaml` (formato Backstage).
- `templates/`: scaffolds para novos labs.

## Como trabalhar

- Idioma: português (BR), tom casual e direto.
- Por fase: escrever/atualizar a página do portal com o conceito, construir a peça, explicar o que foi feito, e ao final preencher "Aprendizados".
- Perguntas de fixação NÃO vão no chat (custam tokens): ficam no portal como `??? question "..."` (bloco recolhível) com a resposta dentro. No chat, só o roteiro do que observar.
- **Reprodutibilidade:** tudo deve ser recriável só com o conteúdo do repo (compose, provisioning, lockfiles, imagens com versão fixa). Nada de passo manual na UI nem estado que só exista num volume. Ao adicionar uma peça, atualizar o README se mudar o "como subir do zero".
- Não commitar nem dar push sem o usuário pedir.
- Python via `uv` (grupos de dependência em `pyproject.toml`). Portal: `make portal`.
- Dados e modelos gerados ficam fora do git (ver `.gitignore`).

## Estado

Lab 1, fase 1 em andamento: Prometheus (9090), Grafana (3000) e target-app (host 8001) sobem com `make up`. Locust (ciclo de 30 min) e dashboard 'Golden Signals' (Grafana, pasta Lab) prontos. Falta escrever 'Aprendizados' da fase 1. Fases 2-5 planejadas.
Portas no host: portal 8000, app 8001, Prometheus 9090, Grafana 3000.
