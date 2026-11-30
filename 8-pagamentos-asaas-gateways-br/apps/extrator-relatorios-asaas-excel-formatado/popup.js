document.getElementById('toggleBtn').onclick = () => {
  chrome.tabs.query({active: true, currentWindow: true}, function(tabs) {
    chrome.scripting.executeScript({
      target: {tabId: tabs[0].id},
      function: () => { alert('Funcionalidade Asaas ativada com sucesso!'); }
    });
  });
};