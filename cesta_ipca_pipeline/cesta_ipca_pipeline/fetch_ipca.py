import requests
import json
from sqlalchemy.orm import sessionmaker
from cesta_ipca_pipeline.pipelines import engine, IPCA
from datetime import datetime

Session = sessionmaker(bind=engine)
session = Session()

print("Buscando série histórica do IPCA na API do Banco Central...")

url = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json"
r = requests.get(url)
data = r.json()

for row in data:
    date_str = row['data']  # dd/mm/aaaa
    try:
        value = float(row['valor'].replace(',', '.'))
        ipca = IPCA(date=date_str[-4:] + '-' + date_str[3:5], value=value)
        session.merge(ipca)  # evita duplicados
    except:
        continue

session.commit()
session.close()
print("IPCA salvo com sucesso!")