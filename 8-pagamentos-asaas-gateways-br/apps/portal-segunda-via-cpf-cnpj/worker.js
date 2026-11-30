// Cloudflare Worker for portal-segunda-via-cpf-cnpj
import { generatePixBrCode } from '../../lib/pix_brcode.js';

export default {
  async fetch(request, env, ctx) {
    const url = new URL(request.url);
    if (url.pathname === '/api/consultar') {
      const doc = url.searchParams.get('doc') || '';
      const pix = generatePixBrCode({
        pixKey: env.PIX_KEY || 'ec3fec13-32ad-409a-9625-0ced9c347bda',
        amount: 149.90,
        txid: 'SEGUNDAVIA'
      });
      return new Response(JSON.stringify({
        status: 'success',
        data: {
          faturas: [
            { id: 'fat_001', valor: 149.90, vencimento: '2026-12-05', pixCopiaECola: pix }
          ]
        }
      }), { headers: { 'Content-Type': 'application/json', 'Access-Control-Allow-Origin': '*' } });
    }
    return new Response('PWA 2ª Via Asaas API Worker Ready', { status: 200 });
  }
};
