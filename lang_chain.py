import os
import warnings
from dotenv import load_dotenv

# 🔇 reduzir warnings
warnings.filterwarnings("ignore")
os.environ["TRANSFORMERS_NO_ADVISORY_WARNINGS"] = "true"
os.environ["HF_HUB_DISABLE_SYMLINKS_WARNING"] = "1"

# LangChain
from langchain_text_splitters import RecursiveCharacterTextSplitter
from langchain_community.document_loaders import PyPDFLoader, TextLoader
from langchain_core.documents import Document
from langchain_groq import ChatGroq
from langchain_classic.chains.summarize import load_summarize_chain
from langchain_core.prompts import PromptTemplate

# Evaluation
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ================= CONFIG =================
load_dotenv()
GROQ_API_KEY = os.getenv("GROQ_API_KEY")

# ================= USE CASES =================
def get_use_case():
    print("\n📌 Escolha o tipo de uso:")
    print("1 - Project Report")
    print("2 - Meeting Transcript")
    print("3 - Knowledge Article")
    print("4 - Technical Document")
    print("5 - Nenhum (custom)")

    choice = input("Escolha: ").strip()

    mapping = {
        "1": "Project Report",
        "2": "Meeting Transcript",
        "3": "Knowledge Article",
        "4": "Technical Document",
        "5": ""
    }

    return mapping.get(choice, "")

# ================= INPUT =================
def get_user_input():
    print("\n📥 Tipo de entrada:")
    print("1 - Texto")
    print("2 - TXT")
    print("3 - PDF")

    choice = input("Escolha: ").strip()

    if choice == "1":
        print("\nCole o texto (ENTER vazio finaliza):")
        lines = []
        while True:
            line = input()
            if line == "":
                break
            lines.append(line)
        return "\n".join(lines), "text"

    elif choice == "2":
        return input("Caminho TXT: "), "txt"

    elif choice == "3":
        return input("Caminho PDF: "), "pdf"

    return get_user_input()

# ================= MODE =================
def get_mode():
    print("\n🧠 Tipo de resumo:")
    print("1 - Short")
    print("2 - Detailed")
    print("3 - Bullet Points")

    return {
        "1": "short",
        "2": "detailed",
        "3": "bullet"
    }.get(input("Escolha: "), "short")

# ================= INSTRUCTION =================
def get_instruction():
    instr = input("\n👉 Instrução adicional (opcional): ").strip()
    return instr if instr else ""

# ================= MODEL =================
def get_model():
    print("\n🤖 Escolha o modelo:")
    print("1 - Llama 4 Scout (rápido e barato)")
    print("2 - Qwen3 32B (melhor qualidade, mais lento)")
    print("3 - GPT OSS 20B (equilíbrio)")

    choice = input("Escolha: ").strip()

    if choice == "1":
        return "meta-llama/llama-4-scout-17b-16e-instruct"
    elif choice == "2":
        return "qwen/qwen3-32b"
    elif choice == "3":
        return "openai/gpt-oss-20b"
    else:
        print("❌ Opção inválida")
        return get_model()

# ================= LOADER =================
def load_docs(source, type_):
    if type_ == "text":
        return [Document(page_content=source)]
    elif type_ == "txt":
        return TextLoader(source, encoding="utf-8").load()
    elif type_ == "pdf":
        return PyPDFLoader(source).load()

# ================= CHUNK =================
def chunk_docs(docs):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=500,
        chunk_overlap=100
    )
    return splitter.split_documents(docs)

# ================= SAFE OUTPUT =================
def extract_text(result):
    if isinstance(result, dict):
        return result.get("output_text") or str(result)
    return str(result)

# ================= PROMPTS =================
def build_prompts(mode, instruction, use_case):

    base = f"Tipo de documento: {use_case}\n{instruction}" if use_case else instruction

    # -------- MAP PROMPT --------
    if mode == "short":
        map_text = f"""{base}
Resuma o texto abaixo de forma objetiva em até 100 palavras:
{{text}}"""

    elif mode == "detailed":
        map_text = f"""{base}
Faça um resumo detalhado (200-300 palavras) do trecho abaixo:
{{text}}"""

    else:
        map_text = f"""{base}
Resuma o trecho abaixo em bullet points com as ideias principais:
{{text}}"""

    # -------- COMBINE PROMPT --------
    if mode == "short":
        combine_text = f"""{base}
Abaixo estão vários resumos parciais de um mesmo documento.

Gere um resumo final:
- consolidado e coerente
- sem redundâncias
- mantendo apenas os pontos mais importantes
- em até 100 palavras

Resumos:
{{text}}

Resumo final:"""

    elif mode == "detailed":
        combine_text = f"""{base}
Abaixo estão vários resumos parciais.

Sua tarefa:
- consolidar tudo em um único resumo detalhado (200-300 palavras)
- remover redundâncias
- organizar de forma lógica
- garantir fluidez e clareza

Resumos:
{{text}}

Resumo final:"""

    else:
        combine_text = f"""{base}
Abaixo estão vários resumos parciais.

Gere bullet points finais:
- consolidados
- sem repetição
- organizados por relevância
- destacando as ideias principais

Resumos:
{{text}}

Resultado final:"""

    return (
        PromptTemplate(template=map_text, input_variables=["text"]),
        PromptTemplate(template=combine_text, input_variables=["text"])
    )

# ================= SUMMARIZE =================
def summarize(docs, mode, instruction, model_name, use_case):

    llm = ChatGroq(
        model_name=model_name,
        temperature=0.3,
        api_key=GROQ_API_KEY
    )

    map_prompt, combine_prompt = build_prompts(mode, instruction, use_case)

    chain = load_summarize_chain(
        llm,
        chain_type="map_reduce",
        map_prompt=map_prompt,
        combine_prompt=combine_prompt
    )

    result = chain.invoke({"input_documents": docs})

    return extract_text(result)

# ================= EVALUATE =================
def evaluate(original, summary):

    if not isinstance(summary, str):
        summary = str(summary)

    vectorizer = TfidfVectorizer(max_features=100)

    tfidf = vectorizer.fit_transform([original, summary])
    score = cosine_similarity(tfidf[0:1], tfidf[1:2])[0][0]

    return round(score, 3)

# ================= PIPELINE =================
def run():

    use_case = get_use_case()
    source, type_ = get_user_input()
    mode = get_mode()
    instruction = get_instruction()
    model = get_model()

    print(f"\n🚀 Usando modelo: {model}")
    if use_case:
        print(f"📌 Use case: {use_case}")

    docs = load_docs(source, type_)
    full_text = " ".join([d.page_content for d in docs])

    chunks = chunk_docs(docs)

    summary = summarize(chunks, mode, instruction, model, use_case)

    score = evaluate(full_text, summary)

    print("\n" + "="*60)
    print("📄 RESUMO:\n")
    print(summary)

    print("\n📊 Similaridade:", score)

# ================= MAIN =================
if __name__ == "__main__":
    run()