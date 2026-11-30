# Auditor Pré-Autorização de Risco & Validador de CPF na Receita Federal

> **Fábrica 8 • Pagamentos & Gateways BR**  
> **Ecossistema:** `BrasilAPI / Receita Federal / Asaas` • **Mensalidade Sugerida:** `R$ 59,90/mês` • **Status:** Produção Pronta

## 🎯 Proposta de Valor & Dor Resolvida
Analisa situação cadastral do CPF na Receita, consistência de e-mail e velocidade de compra antes de aprovar pedidos de alto valor.

---

## 🚀 Como Implantar em 1 Minuto

### Opção A: Cloudflare Workers (Custo R$ 0,00)
1. Instale o Wrangler: `npm install -g wrangler`
2. No diretório do app, execute:
   ```bash
   wrangler deploy
   ```
3. Configure as variáveis de ambiente com segredos no painel da Cloudflare:
   - `WEBHOOK_SECRET`: Token configurado no painel do Asaas.
   - `PIX_KEY`: Sua chave PIX oficial.

### Opção B: FastAPI / Docker / GCP Cloud Run / Azure Functions
```bash
pip install -r requirements.txt
python main.py
```

### Configuração no Painel do Asaas
1. Acesse **Menu > Configurações da Conta > Integrações > Webhooks**.
2. Cole a URL do seu Worker: `https://seu-worker.workers.dev/webhook`.
3. Selecione os eventos desejados (`Cobrança Vencida`, `Cobrança Recebida`, etc.).
4. Insira o token de autenticação e salve.

---

## 🔒 Conformidade LGPD & Segurança
- Respeita o Código de Defesa do Consumidor (Art. 42).
- Zero armazenamento de dados sensíveis de cartão de crédito.
- Chaves privadas geridas exclusivamente via variáveis de ambiente seguras.
