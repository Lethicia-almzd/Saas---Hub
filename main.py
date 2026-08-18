import os
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from docx import Document
import pandas as pd

# 1. Carrega o arquivo .env com a chave
load_dotenv()

# 2. Configura o cliente do Gemini
client = genai.Client()


def extrair_texto_arquivo(caminho_arquivo):
    """Identifica a extensão do arquivo e extrai o texto correspondente."""
    extensao = os.path.splitext(caminho_arquivo)[1].lower()

    if extensao == '.pdf':
        reader = PdfReader(caminho_arquivo)
        texto = ""
        for pagina in reader.pages:
            texto += (pagina.extract_text() or "") + "\n"
        return texto

    elif extensao == '.docx':
        doc = Document(caminho_arquivo)
        return "\n".join([p.text for p in doc.paragraphs])

    elif extensao in ['.xlsx', '.xls']:
        df = pd.read_excel(caminho_arquivo)
        return df.to_string(index=False)

    elif extensao == '.csv':
        df = pd.read_csv(caminho_arquivo)
        return df.to_string(index=False)

    elif extensao in ['.txt', '.md', '.json', '.html']:
        with open(caminho_arquivo, 'r', encoding='utf-8', errors='ignore') as f:
            return f.read()

    else:
        raise ValueError(f"Formato de arquivo não suportado: {extensao}")


# 3. Exemplo de leitura (ajuste o nome do arquivo conforme necessário)
caminho_arquivo = os.path.join("data", "Progressao_aritmetica.pdf")

print(f"Lendo o documento {caminho_arquivo}...")
texto_extraido = extrair_texto_arquivo(caminho_arquivo)

print("Enviando para o Gemini...")

# 4. Pergunta para o Gemini com base no texto lido
pergunta = "Qual é o assunto principal desse documento?"
prompt = f"Com base no texto abaixo, responda à pergunta.\n\nTexto:\n{texto_extraido}\n\nPergunta: {pergunta}"

resposta = client.models.generate_content(
    model="gemini-3.6-flash",
    contents=prompt,
)

print("\n-> Resposta da IA <-")
print(resposta.text)