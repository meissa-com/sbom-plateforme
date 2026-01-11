#!/bin/bash

# Ensure we are in the project root
cd "$(dirname "$0")/.." || exit

echo "🚀 Démarrage de la Plateforme SBOM..."
echo "=========================================="

# 1. Start Backend
if pgrep -f "uvicorn app.main:app" > /dev/null; then
    echo "⚠️  Backend déjà en cours d'exécution"
else
    echo "▶️  Démarrage du backend..."
    cd backend
    if [ ! -d "venv" ]; then
        echo "❌ Virtual environment 'venv' not found in backend/"
        exit 1
    fi
    source venv/bin/activate
    # Run in background
    nohup uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload > backend.log 2>&1 &
    echo $! > ../backend.pid
    echo "✅ Backend démarré (PID: $(cat ../backend.pid))"
    cd ..
fi

# Wait for backend
echo "⏳ Attente du backend..."
sleep 3

# Check backend health
if curl -s http://localhost:8000/health > /dev/null; then
    echo "✅ Backend opérationnel sur http://localhost:8000"
else
    echo "❌ Échec du démarrage du backend. Vérifiez logs/backend.log"
    echo "Tentative de continuer tout de même..."
fi

# 2. Start Frontend (Vite)
echo "▶️  Démarrage du frontend (Vite)..."
cd frontend
# Check if dist exists (production build) or run dev
if [ -d "dist" ]; then
    echo "📦 Utilisation du build de production..."
    nohup npx vite preview --port 3000 --host > frontend.log 2>&1 &
else
    echo "🛠️  Utilisation du mode développement..."
    nohup npm run dev -- --port 3000 --host > frontend.log 2>&1 &
fi

echo $! > ../frontend.pid
echo "✅ Frontend démarré (PID: $(cat ../frontend.pid))"
cd ..

echo ""
echo "🎉 Plateforme SBOM démarrée avec succès !"
echo "=========================================="
echo "📋 Accès rapide :"
echo "  🌐 Frontend : http://localhost:3000"
echo "  ⚙️  Backend  : http://localhost:8000"
echo "  📚 API Docs : http://localhost:8000/docs"
echo "  🔑 Login    : admin / admin"
echo ""
echo "🔧 Pour arrêter : ./scripts/stop-platform.sh"
