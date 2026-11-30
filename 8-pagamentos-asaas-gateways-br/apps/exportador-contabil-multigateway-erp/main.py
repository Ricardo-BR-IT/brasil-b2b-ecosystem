# -*- coding: utf-8 -*-
"""
Exportador Contábil Multi-Gateway para Conta Azul, Bling, Omie & Domínio (exportador-contabil-multigateway-erp)
FastAPI & Azure Functions HTTP Trigger Entrypoint
"""
import os
import json
from fastapi import FastAPI, Request, HTTPException

app = FastAPI(title="exportador-contabil-multigateway-erp", version="1.0.0")

PIX_KEY = os.getenv("PIX_KEY", "ec3fec13-32ad-409a-9625-0ced9c347bda")

@app.get("/")
def health_check():
    return {
        "app": "exportador-contabil-multigateway-erp",
        "status": "healthy",
        "ecosystem": "Conta Azul / Bling / Omie / Domínio",
        "price_brl": "R$ 69,90/mês"
    }

@app.post("/webhook")
async def handle_webhook(request: Request):
    token = request.headers.get("asaas-access-token") or request.headers.get("access-token")
    secret = os.getenv("WEBHOOK_SECRET")
    if secret and token != secret:
        raise HTTPException(status_code=401, detail="Unauthorized")
    
    payload = await request.json()
    event_type = payload.get("event")
    payment = payload.get("payment", {})

    return {
        "status": "success",
        "event": event_type,
        "payment_id": payment.get("id"),
        "processed": True
    }

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8080)
