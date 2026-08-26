import pandas as pd
import json

print("🚀 Lendo o arquivo CSV do INEP...")

# 1. Lê o arquivo
df = pd.read_csv('ITENS_PROVA_2015.csv', sep=';', encoding='latin1')

# 2. Arrumando a sensibilidade de maiúsculas/minúsculas da Cor
df['TX_COR'] = df['TX_COR'].astype(str).str.strip().str.title()
df_azul = df[df['TX_COR'] == 'Azul']

# Dicionários de conversão
areas_map = {
    'LC': 'Linguagens, Códigos e suas Tecnologias',
    'MT': 'Matemática e suas Tecnologias',
    'CN': 'Ciências da Natureza e suas Tecnologias',
    'CH': 'Ciências Humanas e suas Tecnologias'
}

gabarito_map = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4}

questoes_formatadas = []

for index, row in df_azul.iterrows():
    # Calcula a Dificuldade / Taxa de Erro
    param_b_str = str(row['NU_PARAM_B']).replace(',', '.')
    try:
        dificuldade_tri = float(param_b_str)
    except:
        dificuldade_tri = 0.0
        
    taxa_erro = 50 + (dificuldade_tri * 15)
    taxa_erro = max(10, min(95, taxa_erro))

    # Converte o Gabarito (Letra para Número)
    letra_gabarito = str(row['TX_GABARITO']).strip().upper()
    correct_answer_index = gabarito_map.get(letra_gabarito, 0) # Se vier algo estranho, chuta 0

    # Monta a questão PERFEITA para o Prisma
    questao = {
        "year": 2015,
        "area": areas_map.get(str(row['SG_AREA']).strip(), "Geral"),
        "subject": "Assunto a definir", 
        "text": f"[Questão {row['CO_ITEM']} do INEP] O texto oficial precisa ser importado aqui.",
        "options": [
            "A) Opção 1",
            "B) Opção 2",
            "C) Opção 3",
            "D) Opção 4",
            "E) Opção 5"
        ],
        "correctAnswer": correct_answer_index,
        "explanation": "Explicação pendente para esta questão.",
        "errorRate": round(taxa_erro, 1)
    }
    questoes_formatadas.append(questao)

print(f"📦 Foram extraídas {len(questoes_formatadas)} questões da prova Azul.")

# 3. Salva o JSON final!
with open('2015.json', 'w', encoding='utf-8') as f:
    json.dump(questoes_formatadas, f, ensure_ascii=False, indent=2)

print("✅ Sucesso! O arquivo '2015.json' está pronto para ser enviado ao banco de dados.")