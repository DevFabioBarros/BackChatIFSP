import fitz
import requests
import json

# EXTRAI TEXTO DO PDF
def extrair_texto_pdf(caminho_pdf):
    doc = fitz.open(caminho_pdf)
    texto = ""
    for pagina in doc:
        texto += pagina.get_text()
    return texto

# ENVIA PERGUNTA PARA OLLAMA, USANDO O CONTEXTO DO PDF, RECEBENDO EM STREAM
def perguntar_ao_ollama(modelo, contexto, pergunta):
    prompt = f"""
Você é um assistente que responde perguntas com base no seguinte contexto:

CONTEÚDO DO PDF:
\"\"\"
{contexto}
\"\"\"

Pergunta: {pergunta}
Resposta:"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": modelo,
            "prompt": prompt,
            "stream": True
        },
        stream=True
    )

    if response.status_code != 200:
        return f"Erro ao consultar o modelo: {response.status_code}\n{response.text}"

    resposta_completa = ""
    print("\n📌 Resposta:")
    for line in response.iter_lines():
        if line:
            # Decodifica a linha
            linha_str = line.decode("utf-8")
            try:
                # Parseia a linha como JSON
                dados = json.loads(linha_str)
                texto_parte = dados.get("response", "")
                print(texto_parte, end="", flush=True)
                resposta_completa += texto_parte
            except json.JSONDecodeError:
                # Se não for JSON, apenas imprime a linha bruta
                print(linha_str, end="", flush=True)
                resposta_completa += linha_str

    print()
    return resposta_completa

# USO PRINCIPAL
def main():
    pdf_path = "Regimento_disciplinar.pdf"  # Caminho do PDF
    modelo = "gemma3:1b"

    print("[*] Extraindo texto do PDF...")
    texto_pdf = extrair_texto_pdf(pdf_path)

    while True:
        pergunta = input("\nDigite sua pergunta sobre o PDF (ou 'sair'): ")
        if pergunta.lower() == "sair":
            break

        print("[*] Consultando o modelo...")
        resposta = perguntar_ao_ollama(modelo, texto_pdf, pergunta)

if __name__ == "__main__":
    main()
