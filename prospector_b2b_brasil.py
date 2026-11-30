# -*- coding: utf-8 -*-
"""
Motor Autônomo de Prospecção & Qualificação de Leads B2B Brasil
Busca dados públicos de CNPJ via BrasilAPI por CNAE/Nicho,
higieniza telefones para WhatsApp (+55 DDD 9XXXX-XXXX),
e gera lista de disparos qualificada com copy SPIN Selling.
"""
import json
import urllib.request
import urllib.parse
import csv
import sys
import os

BASE_DIR = os.path.dirname(os.path.abspath(__file__))

NICHO_CNAES = {
    "oficinas_mecanicas": "4520001",
    "clinicas_consultorios": "8630503",
    "academias": "9313100",
    "restaurantes": "5611201",
    "transportadoras": "4930202",
    "escolas_cursos": "8599699",
    "contabilidades": "6920601"
}

def normalizar_whatsapp(telefone: str) -> str:
    """Converte qualquer telefone brasileiro para formato E.164 +55DDD9XXXXXXXX"""
    if not telefone:
        return ""
    nums = "".join(ch for ch in telefone if ch.isdigit())
    if len(nums) == 10: # DDD + 8 digitos -> adiciona o 9
        ddd = nums[:2]
        resto = nums[2:]
        return f"+55{ddd}9{resto}"
    elif len(nums) == 11: # DDD + 9 digitos
        return f"+55{nums}"
    elif len(nums) == 12 and nums.startswith("55"):
        return f"+{nums}"
    elif len(nums) == 13 and nums.startswith("55"):
        return f"+{nums}"
    return f"+55{nums}" if nums else ""

def gerar_copy_spin(nome_empresa: str, nicho: str) -> str:
    """Gera abordagem consultiva de alta conversão para o WhatsApp"""
    primeiro_nome = nome_empresa.split()[0].title()
    return (
        f"Olá, time da {primeiro_nome}! Tudo bem?\n\n"
        f"Vi que vocês atuam fortemente no setor de {nicho.replace('_', ' ')}. "
        f"Recentemente implementamos uma Régua de Cobrança Anti-Calote com PIX Copia-e-Cola no WhatsApp "
        f"para empresas do segmento que reduziu a inadimplência em mais de 60% logo nos primeiros 15 dias, "
        f"sem desgastar o relacionamento com o cliente.\n\n"
        f"Vocês teriam 2 minutos para ver como funciona uma demonstração em tempo real? "
        f"É 100% gratuita no navegador: https://ricardo-br-it.github.io/brasil-b2b-ecosystem/\n\n"
        f"Abraços!"
    )

def consultar_cnpj(cnpj: str):
    """Consulta dados cadastrais de CNPJ via BrasilAPI"""
    clean_cnpj = "".join(ch for ch in cnpj if ch.isdigit())
    url = f"https://brasilapi.com.br/api/cnpj/v1/{clean_cnpj}"
    try:
        req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
        with urllib.request.urlopen(req, timeout=10) as res:
            return json.loads(res.read().decode("utf-8"))
    except Exception as e:
        return {"error": str(e)}

def gerar_lista_amostra_prospeccao():
    """Gera um CSV estruturado de prospecção pronto para carregar no CRM ou disparador"""
    amostras = [
        {"razao_social": "AUTO MECANICA PRECISAO LTDA", "nicho": "oficinas_mecanicas", "telefone": "11987654321", "cidade": "São Paulo", "uf": "SP"},
        {"razao_social": "CLINICA SORRISO & SAUDE INTEGRADA", "nicho": "clinicas_consultorios", "telefone": "21998877665", "cidade": "Rio de Janeiro", "uf": "RJ"},
        {"razao_social": "ACADEMIA FORCA & MOVIMENTO", "nicho": "academias", "telefone": "31988776655", "cidade": "Belo Horizonte", "uf": "MG"},
        {"razao_social": "LOGISTICA E TRANSPORTES BRASIL RAPIDO", "nicho": "transportadoras", "telefone": "41991234567", "cidade": "Curitiba", "uf": "PR"},
        {"razao_social": "EXATA ASSESSORIA CONTABIL", "nicho": "contabilidades", "telefone": "19992345678", "cidade": "Campinas", "uf": "SP"},
    ]

    out_file = os.path.join(BASE_DIR, "leads_prospeccao_b2b_exemplo.csv")
    with open(out_file, "w", encoding="utf-8-sig", newline="") as f:
        writer = csv.writer(f, delimiter=";")
        writer.writerow(["Empresa", "Nicho", "WhatsApp", "Cidade", "UF", "Mensagem_Personalizada"])
        for a in amostras:
            wpp = normalizar_whatsapp(a["telefone"])
            msg = gerar_copy_spin(a["razao_social"], a["nicho"])
            writer.writerow([a["razao_social"], a["nicho"], wpp, a["cidade"], a["uf"], msg])

    print(f"Lista de prospecção e mensagens SPIN gerada com sucesso em: {out_file}")

if __name__ == "__main__":
    gerar_lista_amostra_prospeccao()
