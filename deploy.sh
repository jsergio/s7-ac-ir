#!/bin/bash

# Se não passar parâmetro, a tag principal será 'latest'
VERSION=${1:-"latest"}
DOCKER_USER="sergio7"
IMAGE_NAME="s7-ac-ir"  # <--- Nome blindado contra conflitos!
FULL_IMAGE="$DOCKER_USER/$IMAGE_NAME"

echo "[*] --- INICIANDO BUILDX MULTI-ARCH ---"

# Garante que o builder correto está ativo
docker buildx use s7-builder 2>/dev/null || docker buildx create --name s7-builder --use

# Build e Push
docker buildx build \
  --platform linux/amd64,linux/arm64 \
  -t $FULL_IMAGE:$VERSION \
  -t $FULL_IMAGE:latest \
  --push .

echo "[✔] Build v$VERSION enviado com sucesso!"