# -*- coding: utf-8 -*-
"""Gerador de QR Code PIX EMV Padrão Banco Central do Brasil"""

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

def generate_pix_brcode(
    pix_key: str = "ec3fec13-32ad-409a-9625-0ced9c347bda",
    merchant_name: str = "RICARDO SOUZA",
    merchant_city: str = "SAO PAULO",
    amount: float = 0.0,
    txid: str = "ASAASPRO01"
) -> str:
    def emv(field_id: str, value: str) -> str:
        return f"{field_id}{len(value):02d}{value}"

    gui = emv("00", "br.gov.bcb.pix") + emv("01", pix_key.strip())
    mai = emv("26", gui)
    amt_str = f"{amount:.2f}" if amount > 0 else ""

    payload = (
        emv("00", "01")
        + mai
        + emv("52", "0000")
        + emv("53", "986")
        + (emv("54", amt_str) if amt_str else "")
        + emv("58", "BR")
        + emv("59", merchant_name[:25].upper())
        + emv("60", merchant_city[:15].upper())
        + emv("62", emv("05", txid[:25]))
        + "6304"
    )
    return payload + crc16_ccitt(payload)
