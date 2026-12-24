"""
Análise do funil de vagas com Python.

Este script usa dados de exemplo, gerados para demonstração, com a mesma
estrutura do banco real do crm-vagas. Nenhum dado pessoal ou vaga real
entra aqui. A ideia é mostrar o raciocínio: limpar, agregar e responder
perguntas de negócio, não só rodar código.

Perguntas que ele responde:
1. Qual é a conversão de cada etapa do funil?
2. Modalidade muda a chance de avançar?
3. Nota alta realmente prevê avanço, ou o corte está mal calibrado?
"""

import sqlite3
from collections import Counter

# ---------------------------------------------------------------------------
# 1. Dados de exemplo
# ---------------------------------------------------------------------------
# Em produção, estes dados vêm do SQLite do sistema, com histórico completo
# por vaga gravado por triggers. Aqui gero uma amostra pequena e legível,
# com proporções parecidas com as medidas no funil real.

vagas_exemplo = [
    # (empresa, cargo, modalidade, nota, etapa_final)
    ("Empresa A", "Gerente Comercial", "Remota", 92, "CANDIDATADA"),
    ("Empresa B", "Coordenador de Vendas", "Remota", 88, "EM_PROCESSO"),
    ("Empresa C", "Executivo de Contas Sênior", "Híbrida", 85, "CANDIDATADA"),
    ("Empresa D", "Closer B2B", "Remota", 83, "EM_PROCESSO"),
    ("Empresa E", "Supervisor Comercial", "Presencial", 81, "CANDIDATADA"),
    ("Empresa F", "Analista de Pré-vendas", "Remota", 79, "CANDIDATADA"),
    ("Empresa G", "Vendedor Interno", "Presencial", 78, "ANALISADA"),
    ("Empresa H", "Assistente Comercial", "Híbrida", 76, "CANDIDATADA"),
    ("Empresa I", "BDR", "Remota", 74, "ANALISADA"),
    ("Empresa J", "Consultor de Negócios", "Presencial", 72, "ANALISADA"),
    ("Empresa K", "SDR", "Remota", 71, "DESCARTADA"),
    ("Empresa L", "Representante Comercial", "Presencial", 68, "DESCARTADA"),
    ("Empresa M", "Executivo de Vendas", "Remota", 65, "DESCARTADA"),
    ("Empresa N", "Gerente de Contas", "Híbrida", 90, "EM_PROCESSO"),
    ("Empresa O", "Coordenador Comercial", "Presencial", 84, "ANALISADA"),
    ("Empresa P", "Closer", "Remota", 77, "CANDIDATADA"),
]

# ---------------------------------------------------------------------------
# 2. Banco em memória com a mesma ideia do modelo real
# ---------------------------------------------------------------------------

conexao = sqlite3.connect(":memory:")
cursor = conexao.cursor()

cursor.execute(
    """
    CREATE TABLE oportunidades (
        id INTEGER PRIMARY KEY,
        empresa TEXT,
        cargo TEXT,
        modalidade TEXT,
        nota INTEGER,
        etapa TEXT
    )
    """
)

cursor.executemany(
    "INSERT INTO oportunidades (empresa, cargo, modalidade, nota, etapa) "
    "VALUES (?, ?, ?, ?, ?)",
    vagas_exemplo,
)
conexao.commit()

# ---------------------------------------------------------------------------
# 3. Conversão por etapa
# ---------------------------------------------------------------------------
# Funil de verdade se lê em cascata: quantas entraram, quantas passaram
# do corte, quantas viraram candidatura e quantas avançaram de fato.

total = len(vagas_exemplo)
acima_do_corte = sum(1 for v in vagas_exemplo if v[3] >= 70)
candidatadas = sum(1 for v in vagas_exemplo if v[4] in ("CANDIDATADA", "EM_PROCESSO"))
em_processo = sum(1 for v in vagas_exemplo if v[4] == "EM_PROCESSO")

print("Funil (dados de exemplo)")
print(f"  Captadas:            {total}")
print(f"  Acima do corte 70:   {acima_do_corte} ({acima_do_corte / total:.0%})")
print(f"  Candidatadas:        {candidatadas} ({candidatadas / total:.0%})")
print(f"  Em processo:         {em_processo} ({em_processo / total:.0%})")

# No funil real medido numa semana: 232 captadas, 163 depois dos filtros
# duros, 52 acima do corte e 12 aprovadas para candidatura, cerca de 5%.
# É esse número que justifica o sistema: achar os 5% antes de a vaga fechar.

# ---------------------------------------------------------------------------
# 4. Modalidade muda a chance de avançar?
# ---------------------------------------------------------------------------

por_modalidade = Counter(v[2] for v in vagas_exemplo)
avancaram = Counter(
    v[2] for v in vagas_exemplo if v[4] in ("CANDIDATADA", "EM_PROCESSO")
)

print("\nAvanço por modalidade")
for modalidade, quantidade in por_modalidade.most_common():
    taxa = avancaram[modalidade] / quantidade
    print(f"  {modalidade:10s} {avancaram[modalidade]}/{quantidade} ({taxa:.0%})")

# ---------------------------------------------------------------------------
# 5. A nota prevê avanço?
# ---------------------------------------------------------------------------
# Se vaga de nota alta não avança mais que vaga de nota média, o problema
# não é o corte, é o critério. Foi medindo assim que descobri, no sistema
# real, que o buraco era a lista de cargos, não o corte de 70.

faixas = [(85, 100, "85+"), (70, 84, "70-84"), (0, 69, "abaixo de 70")]

print("\nAvanço por faixa de nota")
for minimo, maximo, rotulo in faixas:
    do_grupo = [v for v in vagas_exemplo if minimo <= v[3] <= maximo]
    if not do_grupo:
        continue
    avancou = sum(1 for v in do_grupo if v[4] in ("CANDIDATADA", "EM_PROCESSO"))
    print(f"  {rotulo:14s} {avancou}/{len(do_grupo)} ({avancou / len(do_grupo):.0%})")

# ---------------------------------------------------------------------------
# 6. A mesma leitura em SQL, direto no banco
# ---------------------------------------------------------------------------

print("\nConsulta SQL: vagas acima do corte, por modalidade")
for modalidade, quantidade, nota_media in cursor.execute(
    """
    SELECT modalidade, COUNT(*), ROUND(AVG(nota), 1)
    FROM oportunidades
    WHERE nota >= 70
    GROUP BY modalidade
    ORDER BY COUNT(*) DESC
    """
):
    print(f"  {modalidade:10s} {quantidade} vagas, nota média {nota_media}")

conexao.close()
