import os
from dotenv import load_dotenv
from google import genai
from pypdf import PdfReader
from docx import Document
import pandas as pd
import streamlit as st

# Configuração da página e identidade visual OmniRead
st.set_page_config(page_title="OmniRead - Corporate Document Intelligence", page_icon="📄", layout="centered")

# Estilos personalizados
st.markdown("""
    <style>
    .stApp { background-color: #121212; }
    div.stButton > button { background-color: #1f77b4 !important; color: white !important; width: 100% !important; }
    </style>
""", unsafe_allow_html=True)

# Carrega variáveis locais se existirem (.env)
load_dotenv()

# Recupera a chave da API com segurança (prioriza os segredos do Streamlit Cloud e fallback para .env)
api_key = st.secrets.get("GEMINI_API_KEY") or os.getenv("GEMINI_API_KEY")

if not api_key:
    st.error("⚠️ A chave GEMINI_API_KEY não foi encontrada. Configure-a nos Secrets do Streamlit Cloud ou no arquivo .env local.")
    st.stop()

# Inicializa o cliente do Gemini com a chave explícita
client = genai.Client(api_key=api_key)

st.title("📄 OmniRead")
st.caption("Inteligência de Documentos Corporativos")

with st.sidebar:
    st.header("Configurações")
    if st.button("🗑️ Limpar Conversa"):
        st.session_state.messages = []
        st.rerun()

# Inicializa histórico de mensagens na sessão
if "messages" not in st.session_state:
    st.session_state.messages = []

# Upload e seleção de múltiplos formatos
os.makedirs("data", exist_ok=True)
formatos_suportados = ["pdf", "docx", "xlsx", "xls", "csv", "txt", "md", "json", "html"]
arquivo_enviado = st.file_uploader("Suba um documento interno", type=formatos_suportados)

if arquivo_enviado:
    caminho_salvo = os.path.join("data", arquivo_enviado.name)
    with open(caminho_salvo, "wb") as f:
        f.write(arquivo_enviado.getbuffer())

# Lista todos os arquivos válidos na pasta data
arquivos = [f for f in os.listdir("data") if any(f.endswith(ext) for ext in formatos_suportados)]
doc_selecionado = st.selectbox("Selecione o arquivo para consulta:", arquivos)

# Função inteligente para extrair texto de diferentes formatos
@st.cache_data
def extrair_texto_arquivo(caminho_arquivo):
    extensao = os.path.splitext(caminho_arquivo)[1].lower()

    if extensao == '.pdf':
        reader = PdfReader(caminho_arquivo)
        return "\n".join([(p.extract_text() or "") for p in reader.pages])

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

    return ""

if doc_selecionado:
    caminho_completo = os.path.join("data", doc_selecionado)
    texto_contexto = extrair_texto_arquivo(caminho_completo)

    # Exibe histórico de mensagens
    for msg in st.session_state.messages:
        with st.chat_message(msg["role"]):
            st.markdown(msg["content"])

    # Entrada do chat
    if prompt := st.chat_input("Como posso ajudar com este documento?"):
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        # Resposta da IA com Gemini
        with st.chat_message("assistant"):
            with st.spinner("Analisando documento corporativo..."):
                full_prompt = f"Contexto do documento:\n{texto_contexto}\n\nPergunta do usuário: {prompt}"
                resposta = client.models.generate_content(
                    model="gemini-3.6-flash",
                    contents=full_prompt,
                )
                st.markdown(resposta.text)
                st.session_state.messages.append({"role": "assistant", "content": resposta.text})