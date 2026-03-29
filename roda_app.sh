#!/bin/bash

# =================================================================
# S7 Smart Home - Utilitário de Limpeza de Porta (V3 - Robusto)
# Alvo: Porta 8077 (Flask / Dashboard)
# Especialmente otimizado para Docker Desktop no macOS
# =================================================================

PORT=8077
GREEN='\033[0;32m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m'

echo -e "${BLUE}[*] Iniciando faxina na porta $PORT...${NC}"

# 1. TENTAR VIA DOCKER PRIMEIRO (FORMA ELEGANTE)
# Verificamos se o comando docker responde antes de qualquer kill
if command -v docker >/dev/null 2>&1 && docker ps >/dev/null 2>&1; then
    echo -e "${BLUE}[*] Verificando containers Docker ativos...${NC}"
    
    # Busca ID do container que está mapeando a porta 8077
    DOCKER_CONTAINER=$(docker ps --filter "publish=$PORT" --format "{{.ID}}")

    if [ ! -z "$DOCKER_CONTAINER" ]; then
        CONTAINER_NAME=$(docker ps --filter "id=$DOCKER_CONTAINER" --format "{{.Names}}")
        echo -e "${RED}[!] Container '$CONTAINER_NAME' detectado. Parando...${NC}"
        docker stop "$DOCKER_CONTAINER" > /dev/null
        echo -e "${GREEN}[✔] Container parado. Porta liberada pelo Docker.${NC}"
        # Aguarda 1 segundo para o socket ser liberado pelo SO
        sleep 1
    else
        echo -e "${GREEN}[✔] Nenhum container Docker ocupando a porta.$NC"
    fi
else
    echo -e "${BLUE}[i] Docker não está ativo no momento. Pulando etapa de containers.${NC}"
fi

# 2. LIMPEZA FINAL VIA LSOF (FORÇA BRUTA)
# Se algo ainda estiver segurando a porta (Python local ou Zombie Process)
echo -e "${BLUE}[*] Verificando processos locais restantes...${NC}"
PID=$(lsof -t -i:$PORT)

if [ -z "$PID" ]; then
    echo -e "${GREEN}[✔] Porta $PORT está totalmente livre e pronta para uso!${NC}"
else
    echo -e "${RED}[!] Conflito local detectado! PID(s): $PID${NC}"
    
    # Identifica o processo para o log
    lsof -i :$PORT
    
    echo -e "${BLUE}[*] Forçando encerramento dos processos...${NC}"
    echo "$PID" | xargs kill -9 2>/dev/null
    
    if [ $? -eq 0 ]; then
        echo -e "${GREEN}[✔] Porta $PORT limpa com sucesso via lsof.${NC}"
    else
        echo -e "${RED}[X] Erro: Não foi possível liberar a porta. Verifique permissões.${NC}"
    fi
fi

echo -e "${BLUE}--- Pode subir o app agora: poetry run python dashboard/app.py ---${NC}"