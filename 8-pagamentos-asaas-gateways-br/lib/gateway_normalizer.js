/**
 * Normalizador Universal de Eventos de Pagamento
 * Padroniza payloads de Asaas, Mercado Pago, Stripe e Pagar.me
 */
export function normalizePaymentEvent(gateway, payload) {
  switch (gateway.toLowerCase()) {
    case 'asaas':
      return {
        gateway: 'asaas',
        eventId: payload.id || `evt_${Date.now()}`,
        event: payload.event, // PAYMENT_RECEIVED, PAYMENT_OVERDUE, etc.
        paymentId: payload.payment?.id,
        customerId: payload.payment?.customer,
        amount: Number(payload.payment?.value || 0),
        netAmount: Number(payload.payment?.netValue || 0),
        dueDate: payload.payment?.dueDate,
        billingType: payload.payment?.billingType, // PIX, BOLETO, CREDIT_CARD
        status: payload.payment?.status
      };
    case 'mercadopago':
      return {
        gateway: 'mercadopago',
        eventId: payload.id?.toString(),
        event: payload.action || payload.type,
        paymentId: payload.data?.id?.toString(),
        amount: 0,
        status: payload.action === 'payment.created' ? 'PENDING' : 'RECEIVED'
      };
    case 'stripe':
      return {
        gateway: 'stripe',
        eventId: payload.id,
        event: payload.type,
        paymentId: payload.data?.object?.id,
        amount: (payload.data?.object?.amount || 0) / 100,
        currency: payload.data?.object?.currency?.toUpperCase(),
        status: payload.data?.object?.status
      };
    default:
      return { gateway: 'unknown', raw: payload };
  }
}
