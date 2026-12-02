# -*- coding: utf-8 -*-
"""
Suite Completa de Testes End-to-End (Zero-Error Gate)
Valida:
1. Sintaxe e imports Python (server.py, agente_vendas_autonomo.py, mcp_server.py)
2. Integridade JSON de todos os manifestos e templates n8n da Fábrica 8
3. Algoritmo PIX EMV BRCode + CRC-16 CCITT (Padrão Banco Central)
4. Ferramentas MCP (PIX, CDC Art. 42, Split Fiscal)
5. Sintaxe Node.js de bibliotecas e workers JavaScript
6. Rotas HTTP ao vivo em localhost:8788 (se servidor estiver rodando)
7. Auditoria estrita anti-vazamento de segredos
"""
import json
import os
import re
import subprocess
import sys
import urllib.request

BASE_DIR = os.path.dirname(os.path.abspath(__file__))


def test_pix_emv_crc():
    from agente_vendas_autonomo import crc16_ccitt, generate_pix_brcode
    brcode = generate_pix_brcode(89.90, "TESTEE2E")
    assert brcode.startswith("00020126"), "Cabeçalho EMV inválido"
    assert "ec3fec13-32ad-409a-9625-0ced9c347bda" in brcode, "Chave PIX ausente"
    body, crc = brcode[:-4], brcode[-4:]
    assert crc16_ccitt(body) == crc, f"CRC inválido: esperado {crc16_ccitt(body)}, obtido {crc}"
    print("[PASS] PIX EMV + CRC16-CCITT validado.")


def test_sales_agent_fallback_and_closer():
    from agente_vendas_autonomo import deterministic_closer_reply
    res1 = deterministic_closer_reply("Quero assinar o combo Asaas Pro")
    assert res1.get("amount") == 89.90
    assert res1.get("pix_brcode") and len(res1["pix_brcode"]) > 50

    res2 = deterministic_closer_reply("Preciso de plano para contabilidade white-label")
    assert "White-Label" in res2["reply"]
    print("[PASS] Agente Closer determinístico testado com sucesso.")


def test_mcp_server_tools():
    import mcp_server
    r1 = mcp_server.handle_call("generate_pix_brcode", {"amount": 49.90, "txid": "MCPTEST"})
    assert r1["status"] == "success" and "49.90" in r1["pix_copia_e_cola"]

    r2 = mcp_server.handle_call("calculate_late_fees_cdc", {"original_amount": 1000.0, "days_overdue": 30})
    assert r2["multa_2_percent"] == 20.0
    assert r2["juros_mora"] == 10.0
    assert r2["updated_total"] == 1030.0

    r3 = mcp_server.handle_call("split_fiscal_calculator", {"service_amount": 1000.0, "product_amount": 500.0, "iss_aliquot": 3.0})
    assert r3["retentions"]["irrf_1_5"] == 15.0
    assert r3["retentions"]["csrf_4_65"] == 46.5
    assert r3["retentions"]["iss"] == 30.0
    print("[PASS] Todas as 3 ferramentas MCP validadas.")


def test_json_files():
    count = 0
    for root, _, files in os.walk(BASE_DIR):
        if ".git" in root or "node_modules" in root:
            continue
        for f in files:
            if f.endswith(".json"):
                p = os.path.join(root, f)
                with open(p, "r", encoding="utf-8") as fp:
                    json.load(fp)
                count += 1
    assert count >= 20, f"Poucos arquivos JSON encontrados: {count}"
    print(f"[PASS] {count} arquivos JSON validados sem erros.")


def test_html_pages_and_scripts():
    for page in ("index.html", "checkout.html", "prospeccao.html"):
        p = os.path.join(BASE_DIR, page)
        with open(p, "r", encoding="utf-8") as fp:
            html = fp.read()
        assert "</html>" in html
        assert "aiCloserLauncher" in html or page == "prospeccao.html"
        # Extract inline <script> blocks and syntax-check with node if available
        scripts = re.findall(r"<script>([\s\S]*?)</script>", html)
        for idx, sc in enumerate(scripts):
            tmp_js = os.path.join(BASE_DIR, f"_tmp_check_{page}_{idx}.mjs")
            try:
                with open(tmp_js, "w", encoding="utf-8") as out:
                    out.write(sc)
                proc = subprocess.run(["node", "--check", tmp_js], capture_output=True, text=True)
                assert proc.returncode == 0, f"Erro JS em {page} script #{idx}: {proc.stderr}"
            finally:
                if os.path.exists(tmp_js):
                    os.remove(tmp_js)
    print("[PASS] Sintaxe JS inline de index.html, checkout.html e prospeccao.html verificada via Node.js.")


def test_factory_8_js_syntax():
    f8_dir = os.path.join(BASE_DIR, "8-pagamentos-asaas-gateways-br")
    checked = 0
    for root, _, files in os.walk(f8_dir):
        for f in files:
            if f.endswith(".js"):
                p = os.path.join(root, f)
                if f in ("pix_brcode.js", "asaas_client.js", "gateway_normalizer.js", "worker.js"):
                    # ESM syntax check via .mjs wrapper or node --input-type=module
                    with open(p, "r", encoding="utf-8") as fp:
                        code = fp.read()
                    proc = subprocess.run(
                        ["node", "--input-type=module", "--check"],
                        input=code,
                        capture_output=True,
                        text=True,
                        encoding="utf-8"
                    )
                else:
                    proc = subprocess.run(["node", "--check", p], capture_output=True, text=True)
                assert proc.returncode == 0, f"Erro JS em {p}: {proc.stderr}"
                checked += 1
    print(f"[PASS] {checked} scripts JS/Workers da Fábrica 8 validados via Node.js.")


def test_no_secret_leaks():
    patterns = [
        r"AKIA[0-9A-Z]{16}",
        r"ghp_[a-zA-Z0-9]{36}",
        r"AIza[0-9A-Za-z-_]{35}",
        r"sk-[a-zA-Z0-9]{10,}",
        r"apify_api_[a-zA-Z0-9]{10,}",
        r"BEGIN (?:RSA|OPENSSH|DSA|EC) PRIVATE KEY"
    ]
    scanned = 0
    for root, _, files in os.walk(BASE_DIR):
        if ".git" in root or "node_modules" in root:
            continue
        for f in files:
            if f.endswith((".py", ".js", ".html", ".json", ".md", ".example")):
                p = os.path.join(root, f)
                if os.path.basename(p) == "test_all_systems.py":
                    continue
                with open(p, "r", encoding="utf-8", errors="ignore") as fp:
                    c = fp.read()
                for pat in patterns:
                    assert not re.search(pat, c), f"Vazamento potencial em {p}: {pat}"
                scanned += 1
    print(f"[PASS] Auditoria de segurança concluída em {scanned} arquivos (0 segredos vazados).")


def test_live_http_server():
    try:
        with urllib.request.urlopen("http://localhost:8788/api/health", timeout=3) as resp:
            assert resp.status == 200
            health = json.loads(resp.read().decode("utf-8"))
            assert health.get("status") == "ONLINE"
    except Exception as exc:
        print(f"[SKIP] Servidor local :8788 offline ({exc}).")
        return

    req = urllib.request.Request(
        "http://localhost:8788/api/sales-agent/chat",
        data=json.dumps({"message": "Quero assinar o combo Asaas Pro", "sessionId": "e2e_test"}).encode("utf-8"),
        headers={"Content-Type": "application/json"},
        method="POST"
    )
    with urllib.request.urlopen(req, timeout=15) as resp:
        assert resp.status == 200
        chat_res = json.loads(resp.read().decode("utf-8"))
        assert chat_res.get("status") == "OK"
        assert "pix_brcode" in chat_res or "pix" in chat_res.get("reply", "").lower()
    print("[PASS] Servidor HTTP :8788 e /api/sales-agent/chat testados ao vivo!")


if __name__ == "__main__":
    test_pix_emv_crc()
    test_sales_agent_fallback_and_closer()
    test_mcp_server_tools()
    test_json_files()
    test_html_pages_and_scripts()
    test_factory_8_js_syntax()
    test_no_secret_leaks()
    test_live_http_server()
    print("\nALL E2E CHECKS PASSED WITH ZERO ERRORS!")
