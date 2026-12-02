# -*- coding: utf-8 -*-
"""
Agente Autônomo de Vendas B2B (SDR + Closer IA 24/7)
Integrado ao 9Router AI Gateway, BrasilAPI (CNPJ Público),
Evolution API (WhatsApp Webhook), SMTP (Cold Email) e PIX BRCode BCB.
"""
import csv
import json
import os
import smtplib
import time
import urllib.error
import urllib.request
from email.message import EmailMessage

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
PIX_KEY = os.getenv("PIX_KEY", "ec3fec13-32ad-409a-9625-0ced9c347bda")
NINEROUTER_URL = os.getenv("NINEROUTER_URL", "http://localhost:20128/v1").rstrip("/")
NINEROUTER_KEY = os.getenv("NINEROUTER_API_KEY", "")
NINEROUTER_MODEL = os.getenv("NINEROUTER_MODEL", "groq/openai/gpt-oss-120b")

SYSTEM_PROMPT = """Você é o Consultor Sênior de Vendas B2B da Ricardo Vieira Forge Cloud (Ecossistema B2B Brasil — 120 Micro-Softwares em 8 Fábricas).
Seu objetivo é atender empresários brasileiros pelo chat/WhatsApp com cordialidade, agilidade e foco em ROI, diagnosticando a dor e fechando a assinatura via PIX.

CATÁLOGO & PLANOS DISPONÍVEIS:
1. Plano Micro-Software Individual: R$ 49,90/mês (qualquer 1 dos 120 micro-apps, ex: OrçaZap, CaixaZap, Conversor XML NF-e, Agendador Anti-Falta).
2. Combo Anti-Calote & Asaas Pro (Fábrica 8): R$ 89,90/mês (Régua Anti-Calote WhatsApp Art. 42 CDC, Renegociador 1-Clique, Dunning Cartão Recusado, Split Fiscal NF-e/NFS-e, Extensões Chrome no painel Asaas).
3. Plano Escritório & White-Label Total: R$ 297,00/mês (todos os 120 micro-sistemas com a marca do cliente + templates n8n + 30% de rev-share para contabilidades/agências).

REGRAS DE FECHAMENTO:
- Seja direto, natural e empático (use parágrafos curtos estilo WhatsApp, sem textão).
- Sempre pergunte qual é o segmento ou maior gargalo atual (inadimplência, cobrança no Asaas, emissão de orçamento/NF-e, conciliação).
- Mostre que o cliente pode testar grátis agora mesmo no navegador sem instalar nada: https://ricardo-br-it.github.io/brasil-b2b-ecosystem/
- Se o cliente demonstrar interesse em contratar ou pedir o pagamento, informe o valor exato do plano recomendado e inclua a tag [GERAR_PIX:VALOR:TXID] (ex: [GERAR_PIX:89.90:ASAASPRO89]) para o sistema anexar automaticamente o código PIX Copia-e-Cola oficial!
"""


def crc16_ccitt(data_str: str) -> str:
    crc = 0xFFFF
    for ch in data_str.encode("utf-8"):
        crc ^= ch << 8
        for _ in range(8):
            if crc & 0x8000:
                crc = ((crc << 1) ^ 0x1021) & 0xFFFF
            else:
                crc = (crc << 1) & 0xFFFF
    return f"{crc:04X}"


def generate_pix_brcode(amount: float, txid: str = "VENDAIA01") -> str:
    def emv(fid: str, val: str) -> str:
        return f"{fid}{len(val):02d}{val}"

    gui = emv("00", "br.gov.bcb.pix") + emv("01", PIX_KEY.strip())
    mai = emv("26", gui)
    amt_str = f"{amount:.2f}" if amount > 0 else ""
    payload = (
        emv("00", "01")
        + mai
        + emv("52", "0000")
        + emv("53", "986")
        + (emv("54", amt_str) if amt_str else "")
        + emv("58", "BR")
        + emv("59", "RICARDO SOUZA")
        + emv("60", "SAO PAULO")
        + emv("62", emv("05", txid[:25]))
        + "6304"
    )
    return payload + crc16_ccitt(payload)


def deterministic_closer_reply(user_message: str) -> dict:
    """Fallback determinístico de alta conversão caso 9Router esteja offline."""
    msg = user_message.lower()
    if any(k in msg for k in ["assinar", "pagar", "pix", "contratar", "fechar", "quero", "comprar"]):
        if any(k in msg for k in ["297", "whitelabel", "white-label", "contabilidade", "agencia", "agência", "todos"]):
            amt, txid, plan = 297.00, "WHITELBL297", "Plano White-Label Total (120 Apps)"
        elif any(k in msg for k in ["49", "individual", "starter", "orcazap", "xml", "1 app"]):
            amt, txid, plan = 49.90, "STARTER49", "Plano Micro-Software Individual"
        else:
            amt, txid, plan = 89.90, "ASAASPRO89", "Combo Anti-Calote & Asaas Pro (Fábrica 8)"
        brcode = generate_pix_brcode(amt, txid)
        return {
            "reply": (
                f"Excelente escolha! Para ativar o **{plan}** (R$ {amt:.2f}/mês) agora mesmo, "
                f"copie o código PIX oficial abaixo e pague no app do seu banco:\n\n"
                f"{brcode}\n\n"
                f"Assim que compensar (em segundos na Wise), já liberamos sua chave e setup!"
            ),
            "pix_brcode": brcode,
            "plan": plan,
            "amount": amt,
            "engine": "deterministic_closer"
        }

    if any(k in msg for k in ["asaas", "calote", "inadimpl", "cobranca", "cobrança", "boleto", "cartao", "cartão"]):
        return {
            "reply": (
                "Para inadimplência e Asaas, nossa solução campeã é o **Combo Anti-Calote & Asaas Pro (R$ 89,90/mês)**:\n"
                "• Dispara cobrança humanizada no WhatsApp (Art. 42 CDC) assim que o boleto vence, já com PIX + multa/juros;\n"
                "• Renegocia em 1 clique e recupera cartão recusado antes do cancelamento.\n\n"
                "Com R$ 4.800 em atraso no mês, o retorno médio é de ~R$ 2.976 recuperados. "
                "Quer que eu gere o PIX de ativação ou prefere testar grátis primeiro no portal?"
            ),
            "engine": "deterministic_closer"
        }

    if any(k in msg for k in ["contabil", "contador", "xml", "nfe", "nf-e", "ofx"]):
        return {
            "reply": (
                "Temos ferramentas **Local-First** (dados não saem do seu computador, 100% LGPD) para converter XML NF-e e extrato OFX para Excel/Domínio/Omie em segundos!\n"
                "Para escritórios contábeis, temos o **Plano White-Label (R$ 297/mês)** com sua marca e **30% de comissão recorrente** nos clientes indicados. Quer ativar ou ver a proposta de parceria?"
            ),
            "engine": "deterministic_closer"
        }

    if any(k in msg for k in ["preco", "preço", "valor", "plano", "quanto"]):
        return {
            "reply": (
                "Nossos planos têm ativação imediata via PIX e garantia de 7 dias:\n"
                "1️⃣ **Individual (1 app):** R$ 49,90/mês\n"
                "2️⃣ **Combo Anti-Calote & Asaas Pro (15 apps):** R$ 89,90/mês (Mais escolhido)\n"
                "3️⃣ **White-Label Total (todos os 120 apps):** R$ 297,00/mês\n\n"
                "Qual deles resolve melhor a dor da sua empresa hoje?"
            ),
            "engine": "deterministic_closer"
        }

    return {
        "reply": (
            "Olá! Sou o Consultor B2B da Ricardo Vieira Forge Cloud. Temos 120 micro-sistemas prontos para "
            "recuperar inadimplência (Asaas/WhatsApp), emitir orçamentos em 3s e automatizar NF-e/ERP.\n\n"
            "Qual é o principal gargalo da sua operação hoje: **cobrança/inadimplência**, **orçamentos no WhatsApp** ou **automação fiscal/ERP**?"
        ),
        "engine": "deterministic_closer"
    }


def ask_sales_agent(user_message: str, history: list = None) -> dict:
    """Chama o cérebro de vendas no 9Router AI Gateway com failover multi-modelo e fallback determinístico."""
    import re
    if not NINEROUTER_KEY:
        return deterministic_closer_reply(user_message)

    messages = [{"role": "system", "content": SYSTEM_PROMPT}]
    if history:
        messages.extend(history[-6:])
    messages.append({"role": "user", "content": user_message})

    candidates = []
    for m_name in (NINEROUTER_MODEL, "groq/openai/gpt-oss-120b", "FREELLM"):
        if m_name and m_name not in candidates:
            candidates.append(m_name)

    last_err = None
    for model_name in candidates:
        payload = {
            "model": model_name,
            "messages": messages,
            "stream": False,
            "temperature": 0.4,
            "max_tokens": 750
        }
        try:
            req = urllib.request.Request(
                f"{NINEROUTER_URL}/chat/completions",
                data=json.dumps(payload).encode("utf-8"),
                headers={
                    "Content-Type": "application/json",
                    "Authorization": f"Bearer {NINEROUTER_KEY}"
                },
                method="POST"
            )
            with urllib.request.urlopen(req, timeout=10) as resp:
                raw_body = resp.read().decode("utf-8").strip()
                first_line = raw_body.splitlines()[0]
                if first_line.startswith("data:"):
                    first_line = first_line[5:].strip()
                data = json.loads(raw_body if raw_body.startswith("{") and raw_body.count("\n") == 0 else first_line)
                reply_text = (data["choices"][0]["message"].get("content") or "").strip()
                if not reply_text:
                    raise ValueError("Resposta vazia do modelo")

                pix_brcode = None
                m = re.search(r"\[GERAR_PIX:([0-9.]+):([A-Za-z0-9]+)\]", reply_text)
                if m:
                    amt = float(m.group(1))
                    txid = m.group(2)
                    pix_brcode = generate_pix_brcode(amt, txid)
                    reply_text = re.sub(
                        r"\[GERAR_PIX:[^\]]+\]",
                        f"\n🔐 *PIX Copia-e-Cola Oficial (R$ {amt:.2f}):*\n`{pix_brcode}`",
                        reply_text
                    )
                return {"reply": reply_text, "pix_brcode": pix_brcode, "engine": f"9router:{model_name}"}
        except Exception as e:
            last_err = str(e)
            continue

    res = deterministic_closer_reply(user_message)
    res["fallback_reason"] = last_err
    return res


def enrich_real_cnpj(cnpj: str) -> dict:
    """Busca dados públicos reais de empresa brasileira na BrasilAPI."""
    clean = "".join(ch for ch in str(cnpj) if ch.isdigit())
    if len(clean) != 14:
        return {"error": "CNPJ deve conter 14 dígitos"}
    url = f"https://brasilapi.com.br/api/cnpj/v1/{clean}"
    req = urllib.request.Request(url, headers={"User-Agent": "BrasilB2BSalesAgent/1.0"})
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    tel_raw = data.get("ddd_telefone_1") or data.get("ddd_telefone_2") or ""
    tel_digits = "".join(ch for ch in tel_raw if ch.isdigit())
    wpp = f"+55{tel_digits}" if tel_digits else ""
    return {
        "cnpj": clean,
        "razao_social": data.get("razao_social", ""),
        "nome_fantasia": data.get("nome_fantasia") or data.get("razao_social", ""),
        "cnae_fiscal_descricao": data.get("cnae_fiscal_descricao", ""),
        "municipio": data.get("municipio", ""),
        "uf": data.get("uf", ""),
        "email": (data.get("email") or "").lower(),
        "telefone": wpp
    }


def send_cold_email(to_email: str, company_name: str, cnae_desc: str) -> bool:
    """Envia e-mail B2B automatizado via SMTP com opt-out LGPD (Zero risco de ban no WhatsApp)."""
    smtp_host = os.getenv("SMTP_HOST", "smtp.gmail.com")
    smtp_port = int(os.getenv("SMTP_PORT", "587"))
    smtp_user = os.getenv("SMTP_USER", "")
    smtp_pass = os.getenv("SMTP_PASS", "")
    if not (smtp_user and smtp_pass and to_email):
        raise RuntimeError("Configure SMTP_USER e SMTP_PASS no .env para envio automático de e-mails.")

    msg = EmailMessage()
    msg["Subject"] = f"Redução de inadimplência e automação PIX para {company_name[:35]}"
    msg["From"] = smtp_user
    msg["To"] = to_email
    msg.set_content(
        f"Olá, equipe da {company_name}!\n\n"
        f"Notamos a atuação de vocês em '{cnae_desc}'. Construímos uma suíte brasileira "
        f"de automação WhatsApp + PIX Copia-e-Cola (integrada a Asaas, Bling, Tiny e Omie) "
        f"que reduz inadimplência e automatiza orçamentos em 3 segundos.\n\n"
        f"Você pode testar gratuitamente direto no navegador (sem cadastro e 100% LGPD):\n"
        f"https://ricardo-br-it.github.io/brasil-b2b-ecosystem/\n\n"
        f"Planos a partir de R$ 49,90/mês com ativação imediata:\n"
        f"https://ricardo-br-it.github.io/brasil-b2b-ecosystem/checkout.html\n\n"
        f"Caso não deseje receber novos contatos B2B, basta responder 'DESCADASTRAR'."
    )
    with smtplib.SMTP(smtp_host, smtp_port, timeout=15) as server:
        server.starttls()
        server.login(smtp_user, smtp_pass)
        server.send_message(msg)
    return True


def send_evolution_whatsapp(phone_digits: str, message: str) -> dict:
    """Envia resposta automática via Evolution API (use apenas em respostas Inbound ou cadência segura)."""
    evo_url = os.getenv("EVOLUTION_API_URL", "").rstrip("/")
    evo_key = os.getenv("EVOLUTION_API_KEY", "")
    evo_inst = os.getenv("EVOLUTION_INSTANCE", "vendas_b2b")
    if not (evo_url and evo_key):
        return {"sent": False, "reason": "EVOLUTION_API_URL/KEY não configurados"}

    endpoint = f"{evo_url}/message/sendText/{evo_inst}"
    payload = {"number": phone_digits, "text": message}
    req = urllib.request.Request(
        endpoint,
        data=json.dumps(payload).encode("utf-8"),
        headers={"Content-Type": "application/json", "apikey": evo_key},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=10) as resp:
        return {"sent": True, "response": json.loads(resp.read().decode("utf-8"))}


if __name__ == "__main__":
    import sys
    if len(sys.argv) > 1 and sys.argv[1] == "--test-chat":
        prompt = " ".join(sys.argv[2:]) or "Tenho muitos boletos vencidos no Asaas, quanto custa?"
        print(json.dumps(ask_sales_agent(prompt), indent=2, ensure_ascii=False))
    elif len(sys.argv) > 1 and sys.argv[1] == "--enrich-cnpj":
        print(json.dumps(enrich_real_cnpj(sys.argv[2]), indent=2, ensure_ascii=False))
    else:
        print("Agente de Vendas B2B Autônomo pronto. Use --test-chat '<msg>' ou --enrich-cnpj '<cnpj>'.")
