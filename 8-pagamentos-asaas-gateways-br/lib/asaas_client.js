/**
 * Cliente de Integração Asaas API v3 & Validação de Webhook
 */
export class AsaasClient {
  constructor(apiKey, isSandbox = false) {
    this.apiKey = apiKey;
    this.baseUrl = isSandbox 
      ? 'https://sandbox.asaas.com/api/v3' 
      : 'https://api.asaas.com/v3';
  }

  async getCustomer(customerId) {
    const res = await fetch(`${this.baseUrl}/customers/${customerId}`, {
      headers: { 'access_token': this.apiKey }
    });
    return res.json();
  }

  async getPayment(paymentId) {
    const res = await fetch(`${this.baseUrl}/payments/${paymentId}`, {
      headers: { 'access_token': this.apiKey }
    });
    return res.json();
  }

  async getPixQrCode(paymentId) {
    const res = await fetch(`${this.baseUrl}/payments/${paymentId}/pixQrCode`, {
      headers: { 'access_token': this.apiKey }
    });
    return res.json();
  }

  static verifyWebhookToken(request, expectedToken) {
    if (!expectedToken) return true;
    const token = request.headers.get('asaas-access-token') || request.headers.get('access-token');
    return token === expectedToken;
  }
}
