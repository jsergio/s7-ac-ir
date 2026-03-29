async function callAPI(endpoint, method = 'POST') {
    try {
        const response = await fetch(`/api${endpoint}`, { method });
        const data = await response.json();
        console.log(`S7 Log: ${endpoint} ->`, data);
        return data;
    } catch (error) {
        console.error("Erro na comunicação S7:", error);
    }
}

function toggleVentilador() {
    callAPI('/vent/toggle').then(res => {
        // Atualiza a cor do ícone conforme o estado
        const btn = document.getElementById('btn-vent');
        btn.classList.toggle('text-blue-400');
    });
}