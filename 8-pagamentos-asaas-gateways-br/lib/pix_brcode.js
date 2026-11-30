/**
 * Gerador de QR Code PIX BR Code (Padrão Banco Central do Brasil)
 * Compatível com Cloudflare Workers e Node.js
 */
export function crc16Ccitt(str) {
  let crc = 0xFFFF;
  const bytes = new TextEncoder().encode(str);
  for (let i = 0; i < bytes.length; i++) {
    crc ^= bytes[i] << 8;
    for (let j = 0; j < 8; j++) {
      if ((crc & 0x8000) !== 0) {
        crc = ((crc << 1) ^ 0x1021) & 0xFFFF;
      } else {
        crc = (crc << 1) & 0xFFFF;
      }
    }
  }
  return crc.toString(16).toUpperCase().padStart(4, '0');
}

export function generatePixBrCode({
  pixKey = "ec3fec13-32ad-409a-9625-0ced9c347bda",
  merchantName = "RICARDO SOUZA",
  merchantCity = "SAO PAULO",
  amount = 0,
  txid = "ASAASPRO01"
} = {}) {
  const emv = (id, val) => `${id}${val.length.toString().padStart(2, '0')}${val}`;
  
  const gui = emv("00", "br.gov.bcb.pix") + emv("01", pixKey.trim());
  const mai = emv("26", gui);
  const amtStr = amount > 0 ? Number(amount).toFixed(2) : "";
  
  let payload = 
    emv("00", "01") +
    mai +
    emv("52", "0000") +
    emv("53", "986") +
    (amtStr ? emv("54", amtStr) : "") +
    emv("58", "BR") +
    emv("59", merchantName.slice(0, 25).toUpperCase()) +
    emv("60", merchantCity.slice(0, 15).toUpperCase()) +
    emv("62", emv("05", txid.slice(0, 25))) +
    "6304";
    
  return payload + crc16Ccitt(payload);
}
