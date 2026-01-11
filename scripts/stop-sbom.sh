#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${RED}🛑 Arrêt de la Plateforme SBOM${NC}"
echo -e "${BLUE}========================================${NC}"

# Stop backend
if [ -f ~/sbom-platform/backend.pid ]; then
    BACKEND_PID=$(cat ~/sbom-platform/backend.pid)
    if kill $BACKEND_PID 2>/dev/null; then
        echo -e "${GREEN}✅ Backend arrêté (PID: $BACKEND_PID)${NC}"
        rm ~/sbom-platform/backend.pid
    else
        echo -e "${YELLOW}⚠️  Backend déjà arrêté${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Aucun PID de backend trouvé, tentative de kill par nom...${NC}"
    pkill -f "uvicorn app.main:app" 2>/dev/null && echo -e "${GREEN}✅ Backend arrêté${NC}" || echo -e "${YELLOW}⚠️  Backend non trouvé${NC}"
fi

# Stop frontend
if [ -f ~/sbom-platform/frontend.pid ]; then
    FRONTEND_PID=$(cat ~/sbom-platform/frontend.pid)
    if kill $FRONTEND_PID 2>/dev/null; then
        echo -e "${GREEN}✅ Frontend arrêté (PID: $FRONTEND_PID)${NC}"
        rm ~/sbom-platform/frontend.pid
    else
        echo -e "${YELLOW}⚠️  Frontend déjà arrêté${NC}"
    fi
else
    echo -e "${YELLOW}⚠️  Aucun PID de frontend trouvé, tentative de kill par nom...${NC}"
    pkill -f "http.server 3000" 2>/dev/null && echo -e "${GREEN}✅ Frontend arrêté${NC}" || echo -e "${YELLOW}⚠️  Frontend non trouvé${NC}"
fi

# Clean up any remaining processes
pkill -f "python3 -m http.server 3000" 2>/dev/null
pkill -f ":3000" 2>/dev/null
pkill -f "uvicorn" 2>/dev/null

# Verify shutdown
echo -e "${YELLOW}⏳ Vérification de l'arrêt...${NC}"
sleep 2

BACKEND_RUNNING=$(pgrep -f "uvicorn app.main:app" | wc -l)
FRONTEND_RUNNING=$(pgrep -f "http.server 3000" | wc -l)

if [ $BACKEND_RUNNING -eq 0 ] && [ $FRONTEND_RUNNING -eq 0 ]; then
    echo -e "${GREEN}✅ Plateforme complètement arrêtée${NC}"
else
    echo -e "${RED}⚠️  Certains processus sont encore en cours d'exécution :${NC}"
    if [ $BACKEND_RUNNING -gt 0 ]; then
        echo -e "  ${RED}• Backend encore actif${NC}"
        pgrep -f "uvicorn app.main:app" | xargs echo "    PIDs:"
    fi
    if [ $FRONTEND_RUNNING -gt 0 ]; then
        echo -e "  ${RED}• Frontend encore actif${NC}"
        pgrep -f "http.server 3000" | xargs echo "    PIDs:"
    fi
    echo -e "${YELLOW}🔄 Tentative de force kill...${NC}"
    pkill -9 -f "uvicorn app.main:app" 2>/dev/null
    pkill -9 -f "http.server 3000" 2>/dev/null
    pkill -9 -f ":3000" 2>/dev/null
fi

echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}🏁 Plateforme SBOM arrêtée${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}📋 État des services :${NC}"
echo -e "  Backend  : $(curl -s http://localhost:8000/health >/dev/null 2>&1 && echo -e "${RED}❌ Toujours en cours${NC}" || echo -e "${GREEN}✅ Arrêté${NC}")"
echo -e "  Frontend : $(curl -s http://localhost:3000 >/dev/null 2>&1 && echo -e "${RED}❌ Toujours en cours${NC}" || echo -e "${GREEN}✅ Arrêté${NC}")"
echo ""
echo -e "${YELLOW}▶️  Pour redémarrer : ${BLUE}./start-sbom.sh${NC}"
