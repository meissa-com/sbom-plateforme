#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${YELLOW}📊 État de la Plateforme SBOM${NC}"
echo -e "${BLUE}========================================${NC}"

# Check backend
BACKEND_PID=$(pgrep -f "uvicorn app.main:app")
if [ -n "$BACKEND_PID" ]; then
    echo -e "${GREEN}✅ Backend : EN COURS (PID: $BACKEND_PID)${NC}"
    
    # Check health
    if HEALTH=$(curl -s http://localhost:8000/health 2>/dev/null); then
        STATUS=$(echo $HEALTH | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('status', 'unknown'))")
        VERSION=$(echo $HEALTH | python3 -c "import sys, json; data=json.load(sys.stdin); print(data.get('version', 'unknown'))")
        echo -e "  📍 URL: http://localhost:8000"
        echo -e "  📊 Statut: $STATUS"
        echo -e "  🏷️  Version: $VERSION"
        echo -e "  📚 Docs: http://localhost:8000/docs"
    else
        echo -e "  ${RED}❌ API non accessible${NC}"
    fi
else
    echo -e "${RED}❌ Backend : ARRÊTÉ${NC}"
fi

echo ""

# Check frontend
FRONTEND_PID=$(pgrep -f "http.server 3000")
if [ -n "$FRONTEND_PID" ]; then
    echo -e "${GREEN}✅ Frontend : EN COURS (PID: $FRONTEND_PID)${NC}"
    
    # Try to access frontend
    if curl -s http://localhost:3000 > /dev/null 2>&1; then
        echo -e "  📍 URL: http://localhost:3000"
        echo -e "  📊 Statut: Accessible"
    else
        echo -e "  ${RED}❌ Interface non accessible${NC}"
    fi
else
    echo -e "${RED}❌ Frontend : ARRÊTÉ${NC}"
fi

echo ""

# Check database
if pgrep -f "postgres" > /dev/null; then
    echo -e "${GREEN}✅ PostgreSQL : EN COURS${NC}"
else
    echo -e "${YELLOW}⚠️  PostgreSQL : ARRÊTÉ (mais peut être lancé par systemd)${NC}"
fi

echo -e "${BLUE}========================================${NC}"

# Check recent logs
echo -e "${YELLOW}📝 Logs récents :${NC}"
echo -e "${BLUE}Backend :${NC}"
tail -5 ~/sbom-platform/backend/backend.log 2>/dev/null || echo "  Aucun log trouvé"
echo ""
echo -e "${BLUE}Frontend :${NC}"
tail -5 ~/sbom-platform/frontend/frontend.log 2>/dev/null || echo "  Aucun log trouvé"

echo -e "${BLUE}========================================${NC}"
echo -e "${YELLOW}🔧 Commandes disponibles :${NC}"
echo -e "  ▶️  Démarrer  : ${GREEN}./start-sbom.sh${NC}"
echo -e "  ⏹️  Arrêter   : ${RED}./stop-sbom.sh${NC}"
echo -e "  📊 Statut    : ${YELLOW}./status-sbom.sh${NC}"
echo -e "${BLUE}========================================${NC}"
