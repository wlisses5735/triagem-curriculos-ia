import os
import pandas as pd
import pdfplumber
import spacy

try:
    print("Carregando o cérebro da IA (spaCy)...")
    nlp = spacy.load("pt_core_news_sm")
except OSError:
    print("ERRO: Você esqueceu do Passo 3! Rode no terminal: python -m spacy download pt_core_news_sm")
    exit()

REQUISITOS_VAGA = ["python", "sql", "comunicação", "vender", "inglês", "liderança"]
PASTA_CURRICULOS = "curriculos"

def extrair_texto_pdf(caminho_arquivo):
    text_content = ""
    try:
        with pdfplumber.open(caminho_arquivo) as pdf:
            for pagina in pdf.pages:
                text_content += pagina.extract_text() or ""
        return text_content
    except Exception as e:
        print(f"Erro ao ler {caminho_arquivo}: {e}")
        return ""

def analisar_curriculos():
    dados_candidatos = []

    if not os.path.exists(PASTA_CURRICULOS):
        print(f"ERRO: Crie uma pasta chamada '{PASTA_CURRICULOS}' e coloque os PDFs.")
        return

    arquivos = [f for f in os.listdir(PASTA_CURRICULOS) if f.endswith(".pdf")]
    print(f"Analisando {len(arquivos)} currículos com Processamento de Linguagem Natural...")

    for arquivo in arquivos:
        caminho = os.path.join(PASTA_CURRICULOS, arquivo)
        texto_bruto = extrair_texto_pdf(caminho)
                
        doc = nlp(texto_bruto)
        

        palavras_do_curriculo = [token.lemma_.lower() for token in doc if not token.is_stop and not token.is_punct]
        
        habilidades_encontradas = []
        pontuacao = 0
        
        for habilidade in REQUISITOS_VAGA:
            if habilidade in palavras_do_curriculo:
                habilidades_encontradas.append(habilidade)
                pontuacao += 1
        
        match_percent = (pontuacao / len(REQUISITOS_VAGA)) * 100

        dados_candidatos.append({
            "Nome do Arquivo": arquivo,
            "Pontuação": pontuacao,
            "Match (%)": f"{match_percent:.1f}%",
            "Habilidades": ", ".join(habilidades_encontradas)
        })

    df = pd.DataFrame(dados_candidatos)
    df = df.sort_values(by="Pontuação", ascending=False)

    print("\n--- RANKING INTELIGENTE ---")
    print(df)
    df.to_excel("ranking_ia.xlsx", index=False)
    print("\nArquivo salvo como 'ranking_ia.xlsx'")

if __name__ == "__main__":
    analisar_curriculos()