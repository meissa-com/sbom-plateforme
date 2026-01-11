#!/bin/bash

echo "📊 État de la Plateforme SBOM"
echo "=========================================="

# Backend
if pgrep -f "uvicorn app.main:app" > /dev/null; then
    echo "✅ Backend : EN COURS"
    echo "  📍 http://localhost:8000"
    echo "  📚 http://localhost:8000/docs"
else
    echo "❌ Backend : ARRÊTÉ"
fi

# Frontend
if pgrep -f "http.server 3000" > /dev/null; then
    echo "✅ Frontend : EN COURS"
    echo "  📍 http://localhost:3000"
else
    echo "❌ Frontend : ARRÊTÉ"
fi

echo ""
echo "🔧 Commandes :"
echo "  ▶️  ./start-platform.sh"
echo "  ⏹️  ./stop-platform.sh"
echo "  📊 ./status-platform.sh"
echo "=========================================="
