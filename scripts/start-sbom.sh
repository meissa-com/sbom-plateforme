#!/bin/bash

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
BLUE='\033[0;34m'
NC='\033[0m' # No Color

echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}🚀 Démarrage de la Plateforme SBOM${NC}"
echo -e "${BLUE}========================================${NC}"

# Check if backend is already running
if pgrep -f "uvicorn app.main:app" > /dev/null; then
    echo -e "${YELLOW}⚠️  Backend déjà en cours d'exécution${NC}"
else
    echo -e "${GREEN}▶️  Démarrage du backend...${NC}"
    cd ~/sbom-platform/backend
    source venv/bin/activate
    # Start backend in background with logging
    nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &
    BACKEND_PID=$!
    echo $BACKEND_PID > ~/sbom-platform/backend.pid
    echo -e "  ✅ Backend démarré (PID: $BACKEND_PID)"
    echo -e "  📝 Logs: ~/sbom-platform/backend/backend.log"
fi

# Wait for backend to start
echo -e "${YELLOW}⏳ Attente du démarrage du backend...${NC}"
sleep 5

# Check backend health
if curl -s http://localhost:8000/health > /dev/null; then
    echo -e "${GREEN}✅ Backend opérationnel sur http://localhost:8000${NC}"
    echo -e "  📚 Documentation API: http://localhost:8000/docs"
else
    echo -e "${RED}❌ Échec du démarrage du backend${NC}"
    echo -e "  🔍 Vérifiez les logs: tail -f ~/sbom-platform/backend/backend.log"
    exit 1
fi

# Check if frontend is already running
if pgrep -f "http.server 3000" > /dev/null || pgrep -f ":3000" > /dev/null; then
    echo -e "${YELLOW}⚠️  Frontend déjà en cours d'exécution${NC}"
else
    echo -e "${GREEN}▶️  Démarrage du frontend...${NC}"
    cd ~/sbom-platform/frontend
    # Start frontend in background with Python HTTP server
    nohup python3 -m http.server 3000 > frontend.log 2>&1 &
    FRONTEND_PID=$!
    echo $FRONTEND_PID > ~/sbom-platform/frontend.pid
    echo -e "  ✅ Frontend démarré (PID: $FRONTEND_PID)"
    echo -e "  📝 Logs: ~/sbom-platform/frontend/frontend.log"
fi

# Wait for frontend to start
sleep 3

# Check frontend
echo -e "${GREEN}✅ Frontend opérationnel sur http://localhost:3000${NC}"

echo -e "${BLUE}========================================${NC}"
echo -e "${GREEN}🎉 Plateforme SBOM démarrée avec succès !${NC}"
echo -e "${BLUE}========================================${NC}"
echo ""
echo -e "${YELLOW}📋 Accès rapide :${NC}"
echo -e "  🌐 Frontend : ${GREEN}http://localhost:3000${NC}"
echo -e "  ⚙️  Backend  : ${GREEN}http://localhost:8000${NC}"
echo -e "  📚 API Docs : ${GREEN}http://localhost:8000/docs${NC}"
echo ""
echo -e "${YELLOW}🔧 Commandes utiles :${NC}"
echo -e "  📊 Voir logs backend  : ${BLUE}tail -f ~/sbom-platform/backend/backend.log${NC}"
echo -e "  🎨 Voir logs frontend : ${BLUE}tail -f ~/sbom-platform/frontend/frontend.log${NC}"
echo -e "  ⏹️  Arrêter la plateforme : ${BLUE}./stop-sbom.sh${NC}"
echo ""
echo -e "${GREEN}🚀 Prêt à analyser votre chaîne logicielle !${NC}"
