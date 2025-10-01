#!/bin/bash

# Script de Execução - Contador de Pessoas
# ========================================

echo "🚪 CONTADOR DE PESSOAS - SISTEMA WEB"
echo "===================================="

# Verificar se está no diretório correto
if [ ! -f "app.py" ]; then
    echo "❌ Arquivo app.py não encontrado"
    echo "💡 Execute este script do diretório contador_pessoas/"
    exit 1
fi

# Verificar Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 não encontrado"
    echo "💡 Instale Python 3.6+ primeiro"
    exit 1
fi

echo "✅ Python encontrado: $(python3 --version)"

# Verificar se install.py existe e está correto
if [ ! -f "install.py" ]; then
    echo "❌ install.py não encontrado"
    exit 1
fi

# Verificar se há erros de sintaxe no install.py
echo "🔍 Verificando install.py..."
python3 -m py_compile install.py 2>/dev/null
if [ $? -ne 0 ]; then
    echo "❌ Erro de sintaxe em install.py"
    echo "💡 Corrija o arquivo install.py primeiro"
    exit 1
fi

# Instalar dependências se necessárias
echo "📦 Verificando dependências..."

python3 -c "import flask, cv2, numpy" 2>/dev/null
if [ $? -ne 0 ]; then
    echo "📥 Instalando dependências..."
    python3 install.py
    
    if [ $? -ne 0 ]; then
        echo "❌ Falha na instalação"
        echo "💡 Tente instalar manualmente:"
        echo "   pip install numpy<2.0 opencv-python-headless Flask Flask-SocketIO --no-cache-dir"
        exit 1
    fi
else
    echo "✅ Dependências OK"
fi

# Verificar câmera
echo "📹 Verificando câmeras..."
if ls /dev/video* 1> /dev/null 2>&1; then
    echo "✅ Câmeras detectadas: $(ls /dev/video*)"
else
    echo "⚠️ Nenhuma câmera detectada"
    echo "💡 Conecte uma webcam USB antes de continuar"
fi

# Criar estrutura de diretórios para histórico
mkdir -p templates historico/backups historico/relatorios historico/exports

# Executar sistema
echo ""
echo "🚀 INICIANDO SERVIDOR WEB COM TEMPO REAL..."
echo ""
echo "📱 Acesse: http://127.0.0.1:5000"
echo "🎥 O sistema detectará pessoas automaticamente"
echo "🚪 Linha vermelha = zona de contagem"
echo "📂 Histórico salvo em: ./historico/"
echo ""
echo "💡 Controles:"
echo "   Ctrl+C = Parar servidor"
echo "   No navegador = Resetar contagem, tela cheia"
echo ""

# Executar com tratamento de erro
python3 app.py

echo ""
echo "👋 Sistema encerrado"
echo "💾 Dados salvos em: contador_pessoas.db"
echo "📁 Histórico em: ./historico/"
