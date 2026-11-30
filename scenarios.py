import copy
import itertools
import pandas as pd
import MCDMAxiom.axiom as ax
import MCDMAxiom.calculate as cal
import minkowski

####################################################
###                 SENARYOLAR                   ###
####################################################
# Prospect profilleri — Seçenek 1: tek tek yaz
PROSPECT_PROFILES = [
    {'name': 'Baseline (Tversky-Kahneman)', 'alpha': 0.88, 'beta': 0.88, 'lambd': 2.25},
    {'name': 'Conservative',            'alpha': 0.70, 'beta': 0.70, 'lambd': 3.00},
    {'name': 'Agressive',               'alpha': 1.10, 'beta': 1.10, 'lambd': 1.20},
    {'name': 'Risk-neutral',            'alpha': 1.00, 'beta': 1.00, 'lambd': 1.50},
]

# Seçenek 2: Grid (tüm kombinasyonlar) — kullanmak için yorumu kaldır
# ALPHAS = [0.5, 0.7, 0.88, 1.0]
# BETAS  = [0.5, 0.7, 0.88, 1.0]
# LAMBDS = [1.0, 1.5, 2.25, 3.0]
# PROSPECT_PROFILES = [{'name': f'a={a}_b={b}_l={l}', 'alpha': a, 'beta': b, 'lambd': l}
#                      for a, b, l in itertools.product(ALPHAS, BETAS, LAMBDS)]

# Minkowski mesafe derecesi (p=1: Manhattan, p=2: Öklid)
P_VALUES = [1, 2]

# Senaryolar = her prospect profili x her p değeri
SCENARIOS = [{**prof, 'p': p} for prof, p in itertools.product(PROSPECT_PROFILES, P_VALUES)]

OUTPUT_FILE = 'scenario_results.csv'

####################################################
###                    VERİ                      ###
####################################################
criteria = ax.readCriteria("test/FeatureList_yat.csv")
weights = ax.readWeights("test/Yat_NoH.csv")
data, dataTypes, cols = ax.readData("test/YatDatam.csv")

# I değerleri data'ya eklenir (Minkowski_Prospect bunu bekliyor). PT parametrelerinden bağımsız, bir kez yeterli.
cal.runMCDMAxiom(criteria, weights, data, dataTypes, cols)

####################################################
###                 ÇALIŞTIR                     ###
####################################################
all_frames = []
for sc in SCENARIOS:
    minkowski.PT_PARAMS = {'alpha': sc['alpha'], 'beta': sc['beta'], 'lambd': sc['lambd']}
    minkowski.MINKOWSKI_P = sc['p']
    print(f"\n>>> Senaryo: {sc['name']}  {minkowski.PT_PARAMS}  p={sc['p']}")

    # Girdiler fonksiyon içinde değişmesin diye her senaryoda kopya veriliyor
    tam_liste, cols3 = minkowski.Minkowski_Prospect(
        copy.deepcopy(criteria), copy.deepcopy(data), list(cols), copy.deepcopy(weights))

    df = pd.DataFrame.from_records(tam_liste, columns=cols3)
    df.insert(0, 'Rank', range(1, len(df) + 1))
    df.insert(0, 'p', sc['p'])
    df.insert(0, 'lambd', sc['lambd'])
    df.insert(0, 'beta', sc['beta'])
    df.insert(0, 'alpha', sc['alpha'])
    df.insert(0, 'Scenario', sc['name'])
    all_frames.append(df)

result = pd.concat(all_frames, ignore_index=True)
result.to_csv(OUTPUT_FILE, index=False, sep=';', decimal=',', encoding='utf-8-sig')
print(f"\n{len(SCENARIOS)} senaryo sonucu '{OUTPUT_FILE}' dosyasına yazıldı.")
