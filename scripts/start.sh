#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(dirname "$SCRIPT_DIR")"

BLUE='\033[0;34m'
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m'

check_docker() {
  if ! command -v docker &>/dev/null; then
    echo -e "${RED}✗ Docker n'est pas installé.${NC}"
    echo ""
    echo "  Installez Docker Desktop : https://docs.docker.com/get-docker/"
    echo "  Ou via votre gestionnaire de paquets :"
    echo "    Ubuntu/Debian : sudo apt install docker.io docker-compose-v2"
    echo "    macOS :         brew install --cask docker"
    exit 1
  fi

  if ! docker info &>/dev/null 2>&1; then
    echo -e "${RED}✗ Le daemon Docker ne tourne pas.${NC}"
    echo ""
    echo "  Lancez Docker Desktop ou exécutez : sudo systemctl start docker"
    exit 1
  fi

  if ! docker compose version &>/dev/null 2>&1; then
    echo -e "${RED}✗ Docker Compose (plugin) n'est pas disponible.${NC}"
    echo ""
    echo "  Installez-le : https://docs.docker.com/compose/install/"
    exit 1
  fi
}

check_docker

echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo -e "${BLUE}  Geo-Match Bénévoles${NC}"
echo -e "${BLUE}━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━━${NC}"
echo ""

cd "$PROJECT_DIR/docker"

case "${1:-up}" in
  up)
    echo -e "${GREEN}▶ Démarrage des services...${NC}"
    echo ""
    docker compose up --build "${@:2}"
    ;;
  down)
    echo -e "${YELLOW}⏹ Arrêt des services...${NC}"
    docker compose down "${@:2}"
    ;;
  logs)
    docker compose logs -f "${@:2}"
    ;;
  rebuild)
    echo -e "${YELLOW}♻ Rebuild complet (sans cache)...${NC}"
    docker compose build --no-cache
    docker compose up "${@:2}"
    ;;
  *)
    echo "Usage: $0 {up|down|logs|rebuild} [options]"
    echo ""
    echo "  up       Démarre les services (défaut)"
    echo "  down     Arrête les services"
    echo "  logs     Affiche les logs en continu"
    echo "  rebuild  Reconstruit sans cache puis démarre"
    echo ""
    echo "Après démarrage :"
    echo "  Frontend  → http://localhost:5173"
    echo "  Backend   → http://localhost:8000/docs"
    exit 1
    ;;
esac
