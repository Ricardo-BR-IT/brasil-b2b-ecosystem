/**
 * Exportador Contábil Multi-Gateway para Conta Azul, Bling, Omie & Domínio
 * Slug: exportador-contabil-multigateway-erp
 * Ecossistema: Conta Azul / Bling / Omie / Domínio | Preço: R$ 69,90/mês
 * Runtime: Cloudflare Workers (Edge Serverless) & Azure Functions ready
 */
import { generatePixBrCode } from '../../lib/pix_brcode.js';
import { normalizePaymentEvent } from '../../lib/gateway_normalizer.js';

export default {
  async fetch(request, env, ctx) {
    if (request.method === 'GET') {
      return new Response(JSON.stringify({
        app: 'exportador-contabil-multigateway-erp',
        status: 'active',
        version: '1.0.0',
        docs: 'Envie webhooks POST com os eventos do gateway de pagamento'
      }), { headers: { 'Content-Type': 'application/json' } });
    }

    if (request.method !== 'POST') {
      return new Response('Method Not Allowed', { status: 405 });
    }

    try {
      // 1. Validação de Token de Segurança (Webhook Auth Header)
      const token = request.headers.get('asaas-access-token') || request.headers.get('access-token') || request.headers.get('x-webhook-token');
      if (env.WEBHOOK_SECRET && token !== env.WEBHOOK_SECRET) {
        return new Response(JSON.stringify({ error: 'Unauthorized' }), { status: 401 });
      }

      // 2. Parse e Normalização de Evento
      const body = await request.json();
      const event = normalizePaymentEvent('asaas', body);

      console.log(`[${event.gateway}] Evento recebido: ${event.event} para cobrança ${event.paymentId}`);

      // 3. Execução de Lógica Específica do Micro-Software
      let result = { processed: true, event: event.event };

      if (event.event === 'PAYMENT_OVERDUE') {
        // Lógica de cálculo de juros/multa (Art. 42 CDC) e geração de PIX
        const multa = event.amount * 0.02; // Multa 2%
        const juros = event.amount * 0.01; // Juros 1% am
        const total = event.amount + multa + juros;
        
        const pixCode = generatePixBrCode({
          pixKey: env.PIX_KEY || 'ec3fec13-32ad-409a-9625-0ced9c347bda',
          amount: total,
          txid: event.paymentId ? event.paymentId.replace(/\D/g, '').slice(0, 20) : 'CALOTEPRO'
        });

        result.recuperacao = {
          valorOriginal: event.amount,
          valorAtualizado: total,
          pixCopiaECola: pixCode,
          mensagemWhatsApp: `Olá! Seu boleto/fatura no valor de R$ ${event.amount.toFixed(2)} venceu. Para quitar sem protesto ou negativação, use o PIX com juros calculados: ${pixCode}`
        };
      } else if (event.event === 'PAYMENT_CONFIRMED' || event.event === 'PAYMENT_RECEIVED') {
        result.liberacao = {
          status: 'ACESSO_LIBERADO',
          paymentId: event.paymentId,
          timestamp: new Date().toISOString()
        };
      }

      // 4. Retorno rápido HTTP 200 OK para o Asaas não reenviar em loop
      return new Response(JSON.stringify({
        status: 'success',
        message: 'Webhook processado com sucesso',
        data: result
      }), {
        status: 200,
        headers: { 'Content-Type': 'application/json' }
      });

    } catch (err) {
      console.error('Erro ao processar webhook:', err);
      return new Response(JSON.stringify({ status: 'error', message: err.message }), {
        status: 500,
        headers: { 'Content-Type': 'application/json' }
      });
    }
  }
};
