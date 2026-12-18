# %%
# Etapa 1: conhecer os dados
import pandas as pd

df = pd.read_parquet("dados_clones.parquet")

# %%
# Tamanho: (linhas, colunas)
print(df.shape)

# %%
# Primeiras linhas
print(df.head().to_string())

# %%
# Tipo de cada coluna
print(df.dtypes)

# %%
# Quantos valores distintos cada coluna tem (ajuda a achar IDs e categorias)
print(df.nunique())

# %%
# Exploração anterior, mantida
df['General Jedi encarregado'].unique()

# %%
# Etapa 1 (cont.): o alvo. Quais valores e quantos de cada?
# Atenção: o nome da coluna tem espaço no fim
print(df['Status '].value_counts())
print(df['Status '].value_counts(normalize=True).round(4))

# %%
# Resumo das colunas numéricas: tem valor absurdo?
print(df.describe().round(2).to_string())

# %%
# Categóricas: grafia e frequência de cada valor
for col in ['General Jedi encarregado', 'Distância Ombro a ombro',
            'Tamanho do crânio', 'Tamanho dos pés']:
    print(f"\n{col}")
    print(df[col].value_counts(dropna=False))

# %%
# Etapa 2: qualidade
# 2.1 Renomear colunas: nomes curtos, sem espaço, sem acento
df = df.rename(columns={
    'p2o_master_id': 'id',
    'Massa(em kilos)': 'massa_kg',
    'General Jedi encarregado': 'general',
    'Estatura(cm)': 'estatura_cm',
    'Distância Ombro a ombro': 'ombro',
    'Tamanho do crânio': 'cranio',
    'Tamanho dos pés': 'pes',
    'Tempo de existência(em meses)': 'tempo_meses',
    'Status ': 'status',
})
print(df.columns.tolist())

# %%
# 2.2 IDs duplicados: quantos?
dup_id = df[df['id'].duplicated(keep=False)]   # todas as linhas cujo id aparece mais de 1x
print("linhas com id repetido:", len(dup_id))
print("ids distintos repetidos:", dup_id['id'].nunique())

# %%
# 2.3 São linhas idênticas (mesmo clone duplicado) ou clones diferentes com o mesmo id?
print("linhas 100% idênticas:", df.duplicated(keep=False).sum())
print(dup_id.sort_values('id').head(10).to_string())
# Conclusão: 0 idênticas -> são clones diferentes com id colidido.
# Decisão: manter as linhas; nunca usar 'id' como chave única nem como variável.


# %%

# %%
# Etapa 3: definir o alvo
# Premissa: "Defeituoso" = não sobreviveu. Modelo só entende número -> 1/0
df['defeituoso'] = (df['status'] == 'Defeituoso').astype(int)

# Conferência: o 1/0 bate com o texto original?
print(pd.crosstab(df['status'], df['defeituoso']))
print("taxa de defeito geral:", round(df['defeituoso'].mean(), 4))

# %%
# Etapa 4: exploração
# 4.1 Categóricas: taxa de defeito por grupo (média do alvo 0/1 = taxa)
taxa_geral = df['defeituoso'].mean()
for col in ['general', 'ombro', 'cranio', 'pes']:
    t = (df.groupby(col)['defeituoso']
           .agg(clones='size', taxa='mean')
           .sort_values('taxa', ascending=False))
    t['vs_geral'] = (t['taxa'] / taxa_geral).round(2)   # 1.0 = igual à média
    t['taxa'] = (t['taxa'] * 100).round(2)
    print(f"\n{col}  (taxa geral = {taxa_geral*100:.2f}%)")
    print(t.to_string())
