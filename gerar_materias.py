import json
import re
import unicodedata

print("⚙️ Analisando o arquivo assuntos_materias.txt de forma inteligente...")

icones_map = {
    "portuguesa": "book-open", "literatura": "book", "artes": "palette",
    "fisica": "running", "ingles": "globe", "espanhol": "globe",
    "historia": "landmark", "geografia": "map", "filosofia": "brain",
    "sociologia": "users", "biologia": "leaf", "quimica": "flask",
    "matematica": "calculator"
}

def criar_slug(texto):
    texto = unicodedata.normalize('NFKD', texto).encode('ASCII', 'ignore').decode('utf-8')
    return re.sub(r'[^a-z0-9]+', '-', texto.lower()).strip('-')

def definir_icone(nome):
    slug_nome = criar_slug(nome)
    if "educacao-fisica" in slug_nome: return "running"
    if "fisica" in slug_nome and "educacao" not in slug_nome: return "atom"
    for chave, icone in icones_map.items():
        if chave in slug_nome: return icone
    return "book"

materias = []
materia_atual = None
aula_atual = None

# Variáveis para guardar os vídeos e referências gerais da matéria
lendo_videos = False
lendo_refs = False
videos_materia = []
refs_materia = []

try:
    with open('assuntos_materias.txt', 'r', encoding='utf-8') as f:
        linhas = f.readlines()
except FileNotFoundError:
    print("❌ Erro: O arquivo 'assuntos_materias.txt' não foi encontrado.")
    exit()

for linha in linhas:
    linha_limpa = linha.strip()
    if not linha_limpa: continue

    # 1. Identifica a Matéria (Ex: *Língua Portuguesa:)
    match_materia = re.match(r'^\*\s*([^:]+):?\s*$', linha_limpa)
    if match_materia:
        # Se estava em uma matéria antes, distribui os vídeos e refs encontrados para todas as aulas dela
        if materia_atual:
            for aula in materia_atual["lessons"]:
                aula["videos"] = videos_materia
                aula["references"] = refs_materia

        nome_materia = match_materia.group(1).strip()
        materia_atual = {
            "name": nome_materia, "slug": criar_slug(nome_materia),
            "icon": definir_icone(nome_materia), "lessons": []
        }
        materias.append(materia_atual)
        
        # Reseta os blocos para a nova matéria
        videos_materia = []
        refs_materia = []
        lendo_videos = False
        lendo_refs = False
        aula_atual = None
        continue

    # 2. Identifica os Tópicos (Aulas, Onde Estudar, Referências)
    match_aula = re.match(r'^\s*-\s+(.+)$', linha)
    if match_aula:
        nome_aula = match_aula.group(1).strip()
        
        # O script identifica sozinho as seções especiais!
        if "Onde Estudar" in nome_aula:
            lendo_videos = True
            lendo_refs = False
            aula_atual = None
            continue
        elif "Referências" in nome_aula:
            lendo_videos = False
            lendo_refs = True
            aula_atual = None
            continue
        else:
            # É uma aula normal
            lendo_videos = False
            lendo_refs = False
            aula_atual = {"title": nome_aula, "content": "", "videos": [], "references": []}
            materia_atual["lessons"].append(aula_atual)
            continue

    # 3. Processa o conteúdo dependendo de onde o script está lendo
    if lendo_videos:
        # Extrai tudo que está entre aspas, ex: Busque por "Nome do Vídeo"
        matches = re.findall(r'Busque por "([^"]+)"', linha_limpa, re.IGNORECASE)
        for m in matches:
            videos_materia.append(m)
            
    elif lendo_refs:
        # Salva o texto da referência bibliográfica
        refs_materia.append(linha_limpa)
        
    elif aula_atual:
        # Mágica para converter a imagem
        linha_texto = re.sub(
            r'\(foto:\s*(https?://[^\)]+)\)\s*(.*)',
            r'![\2](\1)\n*\2*', linha_limpa, flags=re.IGNORECASE
        )
        aula_atual["content"] += linha_texto + "\n\n"

# Garante que a última matéria lida também receba seus vídeos e referências
if materia_atual:
    for aula in materia_atual["lessons"]:
        aula["videos"] = videos_materia
        aula["references"] = refs_materia

# Exporta o JSON final
with open('materias.json', 'w', encoding='utf-8') as f:
    json.dump(materias, f, ensure_ascii=False, indent=2)

print(f"✅ SUCESSO MÁGICO! {len(materias)} matérias processadas. Vídeos e Livros foram linkados sozinhos!")