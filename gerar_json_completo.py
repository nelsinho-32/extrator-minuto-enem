import os
import json
import pandas as pd

print("🚀 Iniciando a extração apenas para o ENEM 2015...")

ano = 2015
csv_path = 'ITENS_PROVA_2015.csv'
base_dir = '2015/questions'
gabarito_map = {'A': 0, 'B': 1, 'C': 2, 'D': 3, 'E': 4}

# 1. Verifica se a pasta 2015 existe
if not os.path.exists(base_dir):
    print(f"❌ Erro: A pasta '{base_dir}' não foi encontrada.")
    exit()

tri_stats = {}

# 2. Lê o CSV do INEP para pegar a Taxa de Erro
if os.path.exists(csv_path):
    print("📊 Lendo CSV do INEP (ITENS_PROVA_2015.csv)...")
    df = pd.read_csv(csv_path, sep=';', encoding='latin1', low_memory=False)
    
    # Filtra apenas a prova Azul
    df['TX_COR'] = df['TX_COR'].astype(str).str.strip().str.title()
    df_azul = df[df['TX_COR'] == 'Azul']
    
    for _, row in df_azul.iterrows():
        pos = int(row['CO_POSICAO']) # A posição de 1 a 180
        
        # Calcula a Taxa de Erro (Dificuldade)
        param_b_str = str(row['NU_PARAM_B']).replace(',', '.')
        try:
            dificuldade_tri = float(param_b_str)
        except:
            dificuldade_tri = 0.0
            
        taxa_erro = 50 + (dificuldade_tri * 15)
        taxa_erro = max(10, min(95, taxa_erro))
        
        tri_stats[pos] = round(taxa_erro, 1)
else:
    print(f"⚠️ Atenção: CSV '{csv_path}' não encontrado. As taxas de erro ficarão vazias.")

super_questoes = []

# 3. Percorre as 180 pastinhas dentro de 2015/questions
print("📂 Entrando nas pastas de questões de 2015...")

for q_dir in sorted(os.listdir(base_dir)):
    # Pula arquivos que não sejam as pastas numeradas (1, 2, 3...)
    if not q_dir.isdigit():
        continue
        
    json_path = os.path.join(base_dir, q_dir, 'details.json')
    
    if not os.path.exists(json_path):
        continue
        
    # Lê o arquivo details.json
    with open(json_path, 'r', encoding='utf-8') as f:
        data = json.load(f)
        
    q_index = data.get('index')
    
    # 4. Formata o Texto (Junta o contexto com a introdução)
    contexto = data.get('context', '') or ''
    introducao = data.get('alternativesIntroduction', '') or ''
    texto_completo = f"{contexto}\n\n{introducao}".strip()
    
    # 5. Formata as Alternativas
    opcoes = []
    for alt in data.get('alternatives', []):
        letra = alt.get('letter', '')
        texto_alt = alt.get('text', '')
        opcoes.append(f"{letra}) {texto_alt}")
        
    # 6. Pega o Gabarito (em número)
    correct_letter = data.get('correctAlternative', 'A')
    correct_index = gabarito_map.get(correct_letter, 0)
    
    # 7. Busca a Taxa de Erro que calculamos no CSV
    error_rate = tri_stats.get(q_index, None)
    
    # Monta a questão final
    questao_final = {
        "year": ano,
        "area": data.get('discipline', 'Geral'),
        "subject": "Geral", 
        "text": texto_completo,
        "options": opcoes,
        "correctAnswer": correct_index,
        "explanation": "Resolução indisponível no momento.",
        "errorRate": error_rate
    }
    
    super_questoes.append(questao_final)
    
# 8. Exporta o Arquivo Final
output_filename = '2015_COMPLETO.json'
with open(output_filename, 'w', encoding='utf-8') as f:
    json.dump(super_questoes, f, ensure_ascii=False, indent=2)
    
print(f"✅ SUCESSO! O arquivo '{output_filename}' foi gerado com {len(super_questoes)} questões!")