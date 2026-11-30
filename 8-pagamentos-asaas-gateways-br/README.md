# 💳 Fábrica 8 • Gateways de Pagamento, Asaas, PIX & Conciliação BR

Coleção de **15 Micro-Softwares B2B** especializados em automações, recuperação de inadimplência, conciliação e extensões para **Asaas, Mercado Pago, Pagar.me, Stripe BR e Efí Bank**.

---

## 📦 Catálogo dos 15 Micro-Softwares

| # | Software | Categoria | Ecossistema | Preço BRL | Download |
| :- | :--- | :--- | :--- | :--- | :--- |
| **01** | **Asaas Régua Anti-Calote & Cobrança Humanizada no WhatsApp (Art. 42 CDC)** | Recuperação de Inadimplência | `Asaas / Evolution API / Z-API` | **R$ 69,90/mês** | [`asaas-regua-anticalote-whatsapp.zip`](dist/asaas-regua-anticalote-whatsapp.zip) |
| **02** | **Asaas Renegociador Automático 1-Clique: Desconto à Vista ou Parcelado** | Recuperação de Inadimplência | `Asaas API v3` | **R$ 59,90/mês** | [`asaas-renegociador-1clique-desconto.zip`](dist/asaas-renegociador-1clique-desconto.zip) |
| **03** | **Auditor de Taxas, MDR & Antecipação Multi-Gateway (Asaas, MP, Stripe, Pagar.me)** | Conciliação & Auditoria | `Multi-Gateway Financeiro` | **R$ 79,90/mês** | [`auditor-taxas-antecipacao-multigateway.zip`](dist/auditor-taxas-antecipacao-multigateway.zip) |
| **04** | **Exportador Contábil Multi-Gateway para Conta Azul, Bling, Omie & Domínio** | Conciliação & Auditoria | `Conta Azul / Bling / Omie / Domínio` | **R$ 69,90/mês** | [`exportador-contabil-multigateway-erp.zip`](dist/exportador-contabil-multigateway-erp.zip) |
| **05** | **Portal de Autoatendimento 2ª Via de Boleto & PIX por CPF/CNPJ (Zero Suporte)** | Autoatendimento & Suporte | `Asaas / Stripe BR / PWA` | **R$ 49,90/mês** | [`portal-segunda-via-cpf-cnpj.zip`](dist/portal-segunda-via-cpf-cnpj.zip) |
| **06** | **Recuperador Inteligente de Cartão Recusado (Dunning & Fallback PIX no WhatsApp)** | Recuperação de Inadimplência | `Asaas / Stripe / Pagar.me` | **R$ 64,90/mês** | [`recuperador-cartao-recusado-dunning.zip`](dist/recuperador-cartao-recusado-dunning.zip) |
| **07** | **Orquestrador de Split Fiscal Automático (NF-e Produto vs. NFS-e Serviço + Retenções)** | Fiscal & Tributário | `Sefaz / Focus NFe / Nuvemfiscal` | **R$ 89,90/mês** | [`split-fiscal-nfe-nfse-retencoes.zip`](dist/split-fiscal-nfe-nfse-retencoes.zip) |
| **08** | **Disparador Automático de Notas Fiscais Asaas → Focus NFe / eNotas** | Fiscal & Tributário | `Asaas / Focus NFe / eNotas` | **R$ 59,90/mês** | [`emissor-automatico-nfe-asaas-focus.zip`](dist/emissor-automatico-nfe-asaas-focus.zip) |
| **09** | **Gatekeeper de Acesso Asaas → Comunidades & Grupos VIP do WhatsApp** | Controle de Acesso & Comunidades | `Asaas / WhatsApp Evolution API` | **R$ 54,90/mês** | [`gatekeeper-asaas-whatsapp-comunidade.zip`](dist/gatekeeper-asaas-whatsapp-comunidade.zip) |
| **10** | **Gatekeeper de Assinaturas Asaas & Kiwify → Cargos no Discord & Telegram** | Controle de Acesso & Comunidades | `Discord Bot / Telegram Bot` | **R$ 49,90/mês** | [`gatekeeper-asaas-telegram-discord-bot.zip`](dist/gatekeeper-asaas-telegram-discord-bot.zip) |
| **11** | **Gerador de Dossiê Anti-Chargeback em PDF para Disputas de Cartão** | Segurança & Anti-Fraude | `Pagar.me / Stripe / Mercado Pago` | **R$ 74,90/mês** | [`gerador-dossie-antichargeback-pdf.zip`](dist/gerador-dossie-antichargeback-pdf.zip) |
| **12** | **Auditor Pré-Autorização de Risco & Validador de CPF na Receita Federal** | Segurança & Anti-Fraude | `BrasilAPI / Receita Federal / Asaas` | **R$ 59,90/mês** | [`auditor-risco-antifraude-score-br.zip`](dist/auditor-risco-antifraude-score-br.zip) |
| **13** | **Extensão Chrome Overlay: Botão 'Cobrar no WhatsApp' no Painel do Asaas** | Extensão Chrome & Produtividade | `Chrome Web Store (Manifest V3)` | **R$ 39,90/mês** | [`chrome-overlay-asaas-cobranca-whatsapp.zip`](dist/chrome-overlay-asaas-cobranca-whatsapp.zip) |
| **14** | **Extensão Chrome Overlay: Modo Privacidade & Mascaramento LGPD no Asaas** | Extensão Chrome & Produtividade | `Chrome Web Store (Manifest V3)` | **R$ 29,90/mês** | [`chrome-overlay-asaas-modo-privacidade-lgpd.zip`](dist/chrome-overlay-asaas-modo-privacidade-lgpd.zip) |
| **15** | **Extrator de Cobranças Asaas para Excel Formatado em BRL & Gráfico de Inadimplência** | Extensão Chrome & Produtividade | `Chrome Web Store / Worker` | **R$ 44,90/mês** | [`extrator-relatorios-asaas-excel-formatado.zip`](dist/extrator-relatorios-asaas-excel-formatado.zip) |

---

## 🛠️ Tecnologias Utilizadas
- **Cloudflare Workers (Edge Serverless):** Latência < 50ms para ingestão de webhooks sem custos fixos de servidor.
- **Chrome Manifest V3:** 100% Client-Side, sem egress de dados, seguro para operadores financeiros.
- **PIX Banco Central (BR Code EMV):** Algoritmo nativo de cálculo CRC16 e formatação TLV padrão Febraban/Bacen.
- **n8n Workflow Templates:** Integrações prontas para importar com Evolution API, Z-API e ERPs.

## 📄 Licença & Propriedade
Desenvolvido por **Ricardo Vieira** • Todos os direitos reservados.
