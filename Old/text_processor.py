"""
Final Project - Sprint 1: Text Processing Script
Descrição: Script para processamento de texto com extração de emails,
validação de IDs, limpeza de texto e análise de frequência de palavras.
"""

import re
import os

# ==================== 1. EMAIL EXTRACTION FUNCTION ====================

# def extract_emails(text):
#     """
#     Extrai todos os emails válidos de um texto.
    
#     Um email é válido se:
#     - Contém o símbolo @
#     - Tem domínio terminando em .com, .org, .net ou .br
    
#     Args:
#         text (str): Texto para buscar emails
    
#     Returns:
#         list: Lista com emails encontrados
#     """
#     # Padrão regex para emails válidos
#     pattern = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.(com|org|net|br)\b'
#     emails = re.findall(pattern, text, re.IGNORECASE)
    
#     # Retorna emails completos (sem apenas a extensão)
#     valid_emails = re.findall(r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+(?:com|org|net|br)\b', text)
    
#     return valid_emails

def extract_emails(text):
    """
    Extrai todos os emails válidos de um texto.
    
    Um email é válido se:
    - Contém o símbolo @
    - Tem domínio terminando em .com, .org, .net ou .br
    
    Args:
        text (str): Texto para buscar emails
    
    Returns:
        list: Lista com emails encontrados (strings)
    """
    # Padrão regex para emails válidos
    # Usa (?:...) para NÃO capturar apenas a extensão
    pattern = r'\b[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.(?:com|org|net|br)\b'
    
    # re.findall retorna lista de strings completas
    emails = re.findall(pattern, text, re.IGNORECASE)
    
    return emails


# ==================== 2. ID VALIDATION FUNCTION ====================

def validate_employee_ids(id_list):
    """
    Valida IDs de funcionários com padrão específico: AAA-1234
    
    Padrão válido:
    - AAA: exatamente 3 letras maiúsculas
    - 1234: exatamente 4 dígitos
    
    Args:
        id_list (list): Lista de IDs para validar
    
    Returns:
        tuple: (lista_ids_validos, lista_ids_invalidos)
    """
    valid_ids = []
    invalid_ids = []
    
    # Padrão regex: 3 letras maiúsculas, hífen, 4 dígitos
    pattern = r'^[A-Z]{3}-\d{4}$'
    
    for employee_id in id_list:
        # Remove espaços em branco
        employee_id = employee_id.strip()
        
        if re.match(pattern, employee_id):
            valid_ids.append(employee_id)
        else:
            invalid_ids.append(employee_id)
    
    return valid_ids, invalid_ids


# ==================== 3. TEXTCLEANER CLASS ====================

class TextCleaner:
    """
    Classe para limpeza e processamento de texto.
    
    Atributos:
        original_text (str): Texto original fornecido
    
    Métodos:
        remove_extra_spaces(): Remove espaços extras
        remove_special_characters(): Remove caracteres especiais
        to_lowercase(): Converte para minúsculas
    """
    
    def __init__(self, text):
        """
        Inicializa a classe com o texto original.
        
        Args:
            text (str): Texto a ser processado
        """
        self.original_text = text
        self.cleaned_text = text
    
    def remove_extra_spaces(self):
        """
        Remove espaços extras (múltiplos espaços em branco).
        
        Returns:
            str: Texto sem espaços extras
        """
        # Substitui múltiplos espaços por um único espaço
        self.cleaned_text = re.sub(r'\s+', ' ', self.cleaned_text)
        # Remove espaços no início e fim
        self.cleaned_text = self.cleaned_text.strip()
        return self.cleaned_text
    
    def remove_special_characters(self):
        """
        Remove caracteres especiais, mantendo apenas:
        - Letras (a-z, A-Z)
        - Números (0-9)
        - Espaços
        - Pontos (.)
        - Vírgulas (,)
        
        Returns:
            str: Texto sem caracteres especiais
        """
        # Mantém apenas: letras, números, espaços, pontos e vírgulas
        self.cleaned_text = re.sub(r'[^a-zA-Z0-9\s.,]', '', self.cleaned_text)
        return self.cleaned_text
    
    def to_lowercase(self):
        """
        Converte todo o texto para minúsculas.
        
        Returns:
            str: Texto em minúsculas
        """
        self.cleaned_text = self.cleaned_text.lower()
        return self.cleaned_text
    
    def get_cleaned_text(self):
        """
        Retorna o texto limpo.
        
        Returns:
            str: Texto após todas as limpezas
        """
        return self.cleaned_text


# ==================== 4. FILE READER WITH ERROR HANDLING ====================

def read_file(file_path):
    """
    Lê um arquivo .txt com tratamento de erros.
    
    Trata erros como:
    - Arquivo não encontrado
    - Problema de codificação
    
    Args:
        file_path (str): Caminho do arquivo a ler
    
    Returns:
        str: Conteúdo do arquivo ou mensagem de erro
    """
    try:
        # Tenta abrir e ler o arquivo
        with open(file_path, 'r', encoding='utf-8') as file:
            content = file.read()
        return content
    
    except FileNotFoundError:
        return f"❌ Erro: Arquivo '{file_path}' não encontrado."
    
    except UnicodeDecodeError:
        # Tenta com encoding diferente
        try:
            with open(file_path, 'r', encoding='latin-1') as file:
                content = file.read()
            return content
        except Exception as e:
            return f"❌ Erro de codificação: {str(e)}"
    
    except Exception as e:
        return f"❌ Erro ao ler arquivo: {str(e)}"


# ==================== 5. WORD FREQUENCY COUNTER ====================

def count_word_frequency(text):
    """
    Conta a frequência de cada palavra no texto.
    
    Características:
    - Case-insensitive (ignora maiúsculas/minúsculas)
    - Remove pontuação
    - Retorna dicionário {palavra: frequência}
    
    Args:
        text (str): Texto para análise
    
    Returns:
        dict: Dicionário com frequência de palavras
    """
    # Remove pontuação e converte para minúsculas
    text = text.lower()
    text = re.sub(r'[^a-z0-9\s]', '', text)
    
    # Divide em palavras
    words = text.split()
    
    # Conta frequência
    frequency = {}
    for word in words:
        if word:  # Ignora strings vazias
            frequency[word] = frequency.get(word, 0) + 1
    
    # Ordena por frequência (descendente)
    frequency = dict(sorted(frequency.items(), key=lambda x: x[1], reverse=True))
    
    return frequency

# ==================== Extrair IDS do texto. ====================
def extract_employee_ids(text):
    """
    Extrai possíveis IDs de funcionários do texto.
    
    Busca por padrão: letras/números, hífen, números
    
    Args:
        text (str): Texto para buscar IDs
    
    Returns:
        list: Lista com possíveis IDs (serão validados depois)
    """
    # Padrão: qualquer coisa com hífen e números
    # Isso vai pegar: ABC-1234, AB1-2345, XYZ-9999, etc.
    pattern = r'\b[A-Za-z0-9]+-\d+\b'
    
    ids = re.findall(pattern, text)
    return ids


# ==================== 7. MAIN SCRIPT ====================

def main():
    """
    Script principal que conecta todos os componentes.
    """
    print("=" * 60)
    print("TEXT PROCESSING SCRIPT - Sprint 1 Python Fundamentals")
    print("=" * 60)
    
    # Texto de exemplo (pode ser modificado ou carregado de arquivo)
    # sample_text = """
    # Hello team,
    
    # Please contact maria.silva@example.com or HR at hr@company.com.br.
    
    # Employee IDs pending validation:
    # ABC-1234, AB1-2345, XYZ-9999.
    
    # Thank you!
    # """
    
    # print("\n📝 TEXTO ORIGINAL:")
    # print("-" * 60)
    # print(sample_text)

    sample_text = read_file('teste.txt')
    
    print(sample_text)
    # ---- ETAPA 1: LIMPEZA DE TEXTO ----
    print("\n🧹 ETAPA 1: LIMPEZA DE TEXTO")
    print("-" * 60)
    
    cleaner = TextCleaner(sample_text)
    cleaner.remove_extra_spaces()
    cleaner.remove_special_characters()
    cleaner.to_lowercase()
    
    cleaned_text = cleaner.get_cleaned_text()
    print("Texto limpo:")
    print(cleaned_text)
    
    # ---- ETAPA 2: EXTRAÇÃO DE EMAILS ----
    print("\n📧 ETAPA 2: EXTRAÇÃO DE EMAILS")
    print("-" * 60)
    
    emails = extract_emails(sample_text)
    if emails:
        print(f"Emails encontrados ({len(emails)}):")
        for email in emails:
            print(f"  ✓ {email}")
    else:
        print("❌ Nenhum email encontrado.")
    
    # ✅ DEPOIS (extraído do texto)
    # ---- ETAPA 3: VALIDAÇÃO DE IDs ----
    print("\n🔍 ETAPA 3: VALIDAÇÃO DE IDs")
    print("-" * 60)

    # Extrai IDs do texto automaticamente
    ids_to_validate = extract_employee_ids(sample_text)

    if ids_to_validate:
        print(f"IDs encontrados no texto: {ids_to_validate}")
        valid_ids, invalid_ids = validate_employee_ids(ids_to_validate)
        
        print(f"\nIDs válidos ({len(valid_ids)}):")
        for id_valid in valid_ids:
            print(f"  ✓ {id_valid}")
        
        print(f"\nIDs inválidos ({len(invalid_ids)}):")
        for id_invalid in invalid_ids:
            print(f"  ✗ {id_invalid}")
    else:
        print("❌ Nenhum ID encontrado no texto.")
    
    # ---- ETAPA 4: FREQUÊNCIA DE PALAVRAS ----
    print("\n📊 ETAPA 4: FREQUÊNCIA DE PALAVRAS")
    print("-" * 60)
    
    word_freq = count_word_frequency(sample_text)
    print("Top 10 palavras mais frequentes:")
    for i, (word, count) in enumerate(list(word_freq.items())[:10], 1):
        print(f"  {i}. '{word}': {count}x")
    
    print("\n" + "=" * 60)
    print("✅ Processamento concluído!")
    print("=" * 60)


# ==================== EXECUTAR SCRIPT ====================

if __name__ == "__main__":
    main()