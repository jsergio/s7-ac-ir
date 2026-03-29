#!/bin/bash

# Para o script imediatamente em caso de erro
set -e

# Configurações de Identidade
DOCKER_USER="sergio7"
IMAGE_NAME="s7-ac-ir"
VERSION=${1:-"latest"}
FULL_IMAGE="$DOCKER_USER/$IMAGE_NAME"

# Cores para o terminal
GREEN='\033[0;32m'
BLUE='\033[0;34m'
YELLOW='\033[1;33m'
NC='\033[0m'

echo -e "${BLUE}[*] Preparando Build Multi-Arquitetura (Mac ARM -> Dell Intel)${NC}"

# 0. Libera a porta local antes do deploy
if [ -f "./scripts/liberar_porta.sh" ]; then
    echo -e "${YELLOW}[*] Liberando porta via script auxiliar...${NC}"
    bash ./scripts/liberar_porta.sh || true
fi

# 1. Garante que o builder 's7-builder' existe e suporta multi-arch
if ! docker buildx inspect s7-builder > /dev/null 2>&1; then
    echo -e "${YELLOW}[!] Criando novo builder compatível com Multi-Arch...${NC}"
    docker buildx create --name s7-builder --driver docker-container --use
    docker buildx inspect --bootstrap
else
    docker buildx use s7-builder
fi

# 2. Executa o Build e Push simultâneo para o Docker Hub
# O parâmetro --platform é o que garante que o Dell conseguirá ler a imagem (amd64) e o Mac (arm64)
echo -e "${BLUE}[*] Enviando imagem para o Docker Hub: $FULL_IMAGE:$VERSION${NC}"
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t "$FULL_IMAGE:$VERSION" \
  -t "$FULL_IMAGE:latest" \
  --push .

echo -e "${GREEN}[✔] Imagem v$VERSION (Multi-Arch) enviada com sucesso!${NC}"

echo -e "\n${YELLOW}--- PRÓXIMOS PASSOS NO DELL ---${NC}"
echo -e "1. Certifique-se de que a pasta 'config/' existe no Dell."
echo -e "2. Copie o arquivo 'docker-compose.yml' para o Dell."
echo -e "3. No terminal do Dell, execute:"
echo -e "   ${BLUE}docker compose pull && docker compose up -d --force-recreate${NC}"
echo -e "--------------------------------"
