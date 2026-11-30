# -*- coding: utf-8 -*-
import json
import urllib.request
import urllib.error

class AsaasClient:
    def __init__(self, api_key: str, is_sandbox: bool = False):
        self.api_key = api_key
        self.base_url = "https://sandbox.asaas.com/api/v3" if is_sandbox else "https://api.asaas.com/v3"

    def _request(self, endpoint: str, method: str = "GET", data: dict = None):
        url = f"{self.base_url}{endpoint}"
        req = urllib.request.Request(url, method=method)
        req.add_header("access_token", self.api_key)
        req.add_header("Content-Type", "application/json")
        body = json.dumps(data).encode("utf-8") if data else None
        with urllib.request.urlopen(req, data=body, timeout=10) as response:
            return json.loads(response.read().decode("utf-8"))

    def get_payment(self, payment_id: str):
        return self._request(f"/payments/{payment_id}")

    def get_pix_qrcode(self, payment_id: str):
        return self._request(f"/payments/{payment_id}/pixQrCode")
