#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${YELLOW}🔄 Redémarrage de la Plateforme SBOM${NC}"
echo -e "${BLUE}========================================${NC}"

# Stop first
echo -e "${YELLOW}⏹️  Arrêt en cours...${NC}"
./stop-sbom.sh > /dev/null 2>&1

# Wait a bit
sleep 3

# Start again
echo -e "${YELLOW}🔄 Redémarrage...${NC}"
./start-sbom.sh
