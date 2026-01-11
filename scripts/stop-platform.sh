#!/bin/bash

# Ensure we are in the project root
cd "$(dirname "$0")/.." || exit

echo "🛑 Arrêt de la Plateforme SBOM..."
echo "=========================================="

# 1. Stop Backend
if [ -f backend.pid ]; then
    PID=$(cat backend.pid)
    echo "⏹️  Arrêt du backend (PID: $PID)..."
    kill $PID 2>/dev/null 
    # Wait for it to die
    sleep 1
    # Force kill if needed
    kill -9 $PID 2>/dev/null && echo "✅ Backend forcé à l'arrêt" || echo "✅ Backend arrêté"
    rm -f backend.pid
else
    echo "⏹️  Arrêt du backend (par nom de processus)..."
    pkill -f "uvicorn app.main:app" 2>/dev/null && echo "✅ Backend arrêté" || echo "⚠️  Backend non trouvé"
fi

# 2. Stop Frontend
if [ -f frontend.pid ]; then
    PID=$(cat frontend.pid)
    echo "⏹️  Arrêt du frontend (PID: $PID)..."
    # Kill the process and its children (npm starts node which starts vite)
    pkill -P $PID 2>/dev/null
    kill $PID 2>/dev/null && echo "✅ Frontend arrêté" || echo "⚠️  Frontend déjà arrêté"
    rm -f frontend.pid
else
    echo "⏹️  Arrêt du frontend (par nom de processus)..."
    # Kill vite directly
    pkill -f "vite" 2>/dev/null && echo "✅ Frontend (Vite) arrêté" || echo "⚠️  Frontend non trouvé"
fi

echo ""
echo "🏁 Plateforme SBOM arrêtée"
echo "=========================================="
