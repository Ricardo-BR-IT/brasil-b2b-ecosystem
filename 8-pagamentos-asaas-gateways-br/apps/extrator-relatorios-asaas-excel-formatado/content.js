// Content Script for extrator-relatorios-asaas-excel-formatado
console.log("[Asaas B2B Extension] Loaded: Extrator de Cobranças Asaas para Excel Formatado em BRL & Gráfico de Inadimplência");

function injectFeature() {
  if ("extrator-relatorios-asaas-excel-formatado".includes("whatsapp")) {
    const rows = document.querySelectorAll("tr");
    rows.forEach(tr => {
      if (!tr.querySelector(".btn-cobrar-zap") && tr.innerText.includes("Vencida")) {
        const btn = document.createElement("button");
        btn.className = "btn-cobrar-zap";
        btn.innerText = "💬 WhatsApp";
        btn.style = "background:#10b981;color:#fff;border:none;border-radius:4px;padding:4px 8px;margin-left:8px;cursor:pointer;font-weight:bold;";
        btn.onclick = () => {
          const msg = encodeURIComponent("Olá! Segue lembrete da sua fatura em aberto no Asaas. Para liquidar via PIX instantâneo com desconto, acesse a chave oficial ou responda aqui.");
          window.open(`https://web.whatsapp.com/send?text=${msg}`, "_blank");
        };
        tr.children[tr.children.length - 1]?.appendChild(btn);
      }
    });
  } else if ("extrator-relatorios-asaas-excel-formatado".includes("privacidade")) {
    document.querySelectorAll(".customer-name, .amount-value, .cpf-cnpj").forEach(el => {
      el.style.filter = "blur(5px)";
      el.style.transition = "filter 0.3s";
    });
  }
}

setInterval(injectFeature, 2000);
