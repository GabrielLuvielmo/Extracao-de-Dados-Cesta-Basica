import pandas as pd
from sqlalchemy import create_engine
from datetime import datetime

engine = create_engine('sqlite:///cesta_basica.db')

# Categorias
basic_items = ['arroz', 'feijao', 'oleo', 'acucar', 'cafe']
bonus_items = ['macarrao', 'farinha', 'sal']

def get_cheapest_and_expensive(category):
    df = pd.read_sql(f"SELECT * FROM products WHERE category='{category}'", engine)
    if df.empty:
        return None, None
    df['price'] = pd.to_numeric(df['price'], errors='coerce')
    cheapest = df.loc[df['price'].idxmin()]
    expensive = df.loc[df['price'].idxmax()]
    return cheapest, expensive

print("Gerando relatórios da cesta básica (Angeloni - Florianópolis)...\n")

# Cesta básica mínima e máxima
min_basic = 0
max_basic = 0
min_composition = []
max_composition = []

for cat in basic_items:
    cheap, exp = get_cheapest_and_expensive(cat)
    if cheap is not None:
        min_basic += cheap['price']
        min_composition.append(f"{cat}: {cheap['name']} | R${cheap['price']:.2f} | 1 un")
    if exp is not None:
        max_basic += exp['price']
        max_composition.append(f"{cat}: {exp['name']} | R${exp['price']:.2f} | 1 un")

# Cesta + complemento
min_full = min_basic
max_full = max_basic
for cat in bonus_items:
    cheap, exp = get_cheapest_and_expensive(cat)
    if cheap is not None:
        min_full += cheap['price']
    if exp is not None:
        max_full += exp['price']

print("CESTA BÁSICA MÍNIMA (valor atual):")
print(f"Valor: R${min_basic:.2f}")
print("Composição:\n" + "\n".join(min_composition))
print(f"\nValor com complemento: R${min_full:.2f}\n")

print("CESTA BÁSICA MÁXIMA (valor atual):")
print(f"Valor: R${max_basic:.2f}")
print("Composição:\n" + "\n".join(max_composition))
print(f"\nValor com complemento: R${max_full:.2f}\n")

# Estimativa anos anteriores (deflação IPCA)
print("ESTIMATIVA DE VALORES EM ANOS ANTERIORES (deflação IPCA)\n")
ipca_df = pd.read_sql("SELECT * FROM ipca ORDER BY date", engine)
ipca_df['date'] = pd.to_datetime(ipca_df['date'] + '-01')
ipca_df = ipca_df.sort_values('date')

# Calcula fator acumulado (juros sobre juros)
ipca_df['factor'] = (1 + ipca_df['value']/100).cumprod()
current_factor = ipca_df['factor'].iloc[-1]

for year in range(datetime.now().year-3, datetime.now().year):
    past = ipca_df[ipca_df['date'].dt.year == year]
    if not past.empty:
        past_factor = past['factor'].iloc[-1]
        deflation = current_factor / past_factor
        print(f"   Ano {year}:")
        print(f"   Cesta mínima estimada: R${min_basic / deflation:.2f}")
        print(f"   Cesta máxima estimada: R${max_basic / deflation:.2f}")
        print(f"   Cesta + complemento mínima: R${min_full / deflation:.2f}")
        print(f"   Cesta + complemento máxima: R${max_full / deflation:.2f}\n")

print("Relatórios gerados! (rode novamente após novo scraping)")