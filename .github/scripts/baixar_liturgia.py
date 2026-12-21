"""Baixa a liturgia dos proximos dias da API V3 e guarda um arquivo JSON por dia.
O app usa esses arquivos como reserva quando a API estiver fora do ar."""
import json, os, sys, time, urllib.request, urllib.error
from datetime import date, timedelta

BASE = "https://liturgia.up.railway.app/v3/"
PASTA = "liturgia"
os.makedirs(PASTA, exist_ok=True)


def pegar(url):
    req = urllib.request.Request(url, headers={"User-Agent": "diario-biblico-reserva"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def salvar(dia):
    d, m, a = dia["data"].split("/")
    with open(f"{PASTA}/{a}-{m}-{d}.json", "w", encoding="utf-8") as f:
        json.dump(dia, f, ensure_ascii=False)
    return f"{a}-{m}-{d}"


salvos = []
# 1) tenta o periodo de 7 dias de uma vez
for periodo in (7, 5, 3, 1):
    try:
        dados = pegar(f"{BASE}?periodo={periodo}")
        for dia in (dados if isinstance(dados, list) else [dados]):
            if dia.get("celebracoes"):
                salvos.append(salvar(dia))
        break
    except Exception as e:
        print(f"periodo={periodo} falhou: {e}")
        time.sleep(2)

# 2) completa dia a dia o que faltou
hoje = date.today()
for i in range(7):
    dt = hoje + timedelta(days=i)
    chave = dt.strftime("%Y-%m-%d")
    if chave in salvos:
        continue
    try:
        dia = pegar(f"{BASE}{dt.strftime('%d-%m-%Y')}")
        if dia.get("celebracoes"):
            salvos.append(salvar(dia))
    except Exception as e:
        print(f"{chave} falhou: {e}")

# 3) apaga arquivos com mais de 14 dias
limite = (hoje - timedelta(days=14)).strftime("%Y-%m-%d")
for nome in os.listdir(PASTA):
    if nome.endswith(".json") and nome[:-5] < limite:
        os.remove(os.path.join(PASTA, nome))

print("Guardados:", sorted(set(salvos)))
if not salvos:
    sys.exit(1)
