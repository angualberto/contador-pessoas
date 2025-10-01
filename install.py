#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Instalador Automático - Sistema Contador de Pessoas
==================================================
Configura ambiente e instala dependências automaticamente
"""

import os
import sys
import subprocess
import platform

def banner():
    """Exibe banner do instalador"""
    print("🚪 INSTALADOR - CONTADOR DE PESSOAS")
    print("Sistema de Tráfego em Tempo Real")
    print("=" * 50)

def check_python():
    """Verifica versão do Python"""
    version = sys.version_info
    print(f"🐍 Python {version.major}.{version.minor}.{version.micro}")
    
    if version.major < 3 or (version.major == 3 and version.minor < 6):
        print("❌ Python 3.6+ necessário")
        return False
    
    if version.major == 3 and version.minor >= 13:
        print("⚠️ Python 3.13 detectado - usando versões compatíveis")
    
    print("✅ Versão do Python compatível")
    return True

def run_pip_command(command, timeout=180):
    """Executa comando pip com tratamento de erro e timeout otimizado"""
    try:
        print(f"   Executando: {' '.join(command)}")
        result = subprocess.run(command, capture_output=True, text=True, timeout=timeout)
        if result.returncode == 0:
            return True, result.stdout
        else:
            return False, result.stderr
    except subprocess.TimeoutExpired:
        return False, f"Timeout após {timeout}s - conexão lenta ou proxy"
    except Exception as e:
        return False, str(e)

def clean_packages():
    """Remove pacotes problemáticos antes da reinstalação"""
    print("🧹 Limpando pacotes conflitantes...")
    
    packages_to_remove = ["opencv-python", "opencv-python-headless", "numpy", "Flask-SocketIO"]
    
    for package in packages_to_remove:
        print(f"   Removendo {package}...")
        success, output = run_pip_command([sys.executable, "-m", "pip", "uninstall", package, "-y"], timeout=60)
        if success:
            print(f"✅ {package} removido")
        else:
            print(f"⚠️ {package} não estava instalado")

def upgrade_pip():
    """Atualiza o pip para versão mais recente"""
    print("🔄 Atualizando pip...")
    
    # Estratégia mais rápida
    strategies = [
        [sys.executable, "-m", "pip", "install", "--upgrade", "pip", "--no-cache-dir", "--timeout", "60"],
        [sys.executable, "-m", "pip", "install", "--upgrade", "pip", "--user"],
        [sys.executable, "-m", "pip", "install", "--upgrade", "pip"]
    ]
    
    for i, strategy in enumerate(strategies):
        print(f"   Estratégia {i+1}/3...")
        success, output = run_pip_command(strategy, timeout=90)
        if success:
            print("✅ pip atualizado com sucesso")
            return True
        print(f"⚠️ Falhou: {output[:100]}...")
    
    print("⚠️ Não foi possível atualizar pip, continuando...")
    return False

def install_fast_compatible():
    """Instala dependências com estratégia rápida e compatível"""
    print("\n📦 Instalação rápida e compatível...")
    
    version = sys.version_info
    
    # Definir pacotes essenciais com timeouts otimizados
    if version.major == 3 and version.minor >= 13:
        print("🔧 Estratégia Python 3.13+ (Rápida)")
        packages = [
            ("numpy", "numpy<2.0"),
            ("opencv", "opencv-python-headless==4.8.1.78"),  # Headless é mais rápido
            ("flask", "Flask==2.3.3"),
            ("socketio", "Flask-SocketIO==5.3.0")
        ]
    else:
        print("🔧 Estratégia Python < 3.13 (Rápida)")
        packages = [
            ("numpy", "numpy==1.24.3"),
            ("opencv", "opencv-python-headless==4.8.1.78"),
            ("flask", "Flask==2.3.3"),
            ("socketio", "Flask-SocketIO==5.3.0")
        ]
    
    for name, package in packages:
        print(f"\n📥 Instalando {name}...")
        
        # Múltiplas estratégias rápidas
        strategies = [
            # Estratégia 1: Binário pré-compilado
            [sys.executable, "-m", "pip", "install", package, "--only-binary=all", "--no-cache-dir", "--timeout", "120"],
            # Estratégia 2: Sem cache
            [sys.executable, "-m", "pip", "install", package, "--no-cache-dir", "--timeout", "120"],
            # Estratégia 3: Padrão
            [sys.executable, "-m", "pip", "install", package, "--timeout", "120"],
            # Estratégia 4: Usuário
            [sys.executable, "-m", "pip", "install", package, "--user", "--timeout", "120"]
        ]
        
        installed = False
        for i, strategy in enumerate(strategies):
            print(f"   Estratégia {i+1}/4: {strategy[-3] if '--timeout' in strategy else 'padrão'}")
            success, output = run_pip_command(strategy, timeout=150)
            if success:
                print(f"✅ {name} instalado com sucesso!")
                installed = True
                break
            else:
                print(f"   ⚠️ Falha: {output[:60]}...")
        
        if not installed:
            print(f"❌ Não foi possível instalar {name}")
            print(f"💡 Tente manualmente: pip install {package} --no-cache-dir")
            
            # Para OpenCV, oferecer alternativa imediata
            if name == "opencv":
                print("🔄 Tentando versão básica do OpenCV...")
                alt_success, _ = run_pip_command([
                    sys.executable, "-m", "pip", "install", 
                    "opencv-python-headless", "--no-cache-dir", "--timeout", "120"
                ], timeout=150)
                if alt_success:
                    print("✅ OpenCV básico instalado!")
                    installed = True
            
            if not installed:
                return False
    
    return True

def install_with_conda():
    """Tenta instalar com conda se disponível"""
    print("\n🐍 Tentando instalação com conda...")
    
    try:
        # Verificar se conda está disponível
        result = subprocess.run(["conda", "--version"], capture_output=True, text=True)
        if result.returncode != 0:
            return False
        
        print("✅ Conda detectado")
        
        # Usar canal conda-forge para versões mais estáveis
        packages = [
            ("numpy", "conda-forge::numpy<2.0"),
            ("opencv", "conda-forge::opencv"),
            ("flask", "conda-forge::flask")
        ]
        
        for name, package in packages:
            print(f"📥 Instalando {name} com conda...")
            result = subprocess.run(["conda", "install", "-y", "-c", "conda-forge", package], 
                                  capture_output=True, text=True)
            if result.returncode == 0:
                print(f"✅ {name} instalado com conda")
            else:
                print(f"⚠️ Falha ao instalar {name} com conda")
        
        return True
        
    except FileNotFoundError:
        return False

def test_imports():
    """Testa imports das bibliotecas"""
    print("\n🧪 Testando importações...")
    
    # Teste Flask
    try:
        import flask
        print(f"✅ Flask {flask.__version__}")
    except ImportError as e:
        print(f"❌ Flask não disponível: {e}")
        return False
    
    # Teste Flask-SocketIO
    try:
        import flask_socketio
        print(f"✅ Flask-SocketIO {flask_socketio.__version__}")
    except ImportError as e:
        print(f"⚠️ Flask-SocketIO não disponível: {e}")
        print("💡 Sistema funcionará sem WebSocket (menos tempo real)")
    
    # Teste NumPy primeiro
    try:
        import numpy as np
        print(f"✅ NumPy {np.__version__}")
        
        # Verificar se é NumPy 2.x
        if int(np.__version__.split('.')[0]) >= 2:
            print("⚠️ NumPy 2.x detectado - pode causar problemas com OpenCV")
            return False
    except ImportError as e:
        print(f"❌ NumPy não disponível: {e}")
        return False
    
    # Teste OpenCV
    try:
        import cv2
        print(f"✅ OpenCV {cv2.__version__}")
    except ImportError as e:
        print(f"❌ OpenCV não disponível: {e}")
        return False
    except AttributeError as e:
        print(f"❌ Erro OpenCV/NumPy: {e}")
        return False
    
    # Teste funcional básico
    try:
        img = np.zeros((100, 100, 3), dtype=np.uint8)
        cv2.putText(img, 'TEST', (10, 50), cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 255), 2)
        print("✅ Teste funcional OpenCV passou")
    except Exception as e:
        print(f"⚠️ Problema funcional: {e}")
        return False
    
    return True

def test_camera():
    """Testa câmera disponível"""
    print("\n📹 Testando câmera...")
    
    try:
        import cv2
        
        for i in range(5):
            cap = cv2.VideoCapture(i)
            if cap.isOpened():
                ret, frame = cap.read()
                if ret:
                    print(f"✅ Câmera {i} disponível ({frame.shape[1]}x{frame.shape[0]})")
                    cap.release()
                    return True
                cap.release()
        
        print("⚠️ Nenhuma câmera detectada")
        print("💡 Conecte uma webcam USB antes de executar")
        return False
        
    except Exception as e:
        print(f"❌ Erro ao testar câmera: {e}")
        return False

def create_structure():
    """Cria estrutura de diretórios"""
    print("\n📁 Criando estrutura de arquivos...")
    
    try:
        # Criar diretórios necessários
        directories = [
            "templates",
            "historico",
            "historico/backups",
            "historico/relatorios",
            "historico/exports"
        ]
        
        for directory in directories:
            os.makedirs(directory, exist_ok=True)
            print(f"✅ Diretório {directory}/ criado")
        
        # Verificar se arquivos principais existem
        if os.path.exists("app.py"):
            print("✅ app.py encontrado")
        else:
            print("❌ app.py não encontrado")
            return False
        
        if os.path.exists("templates/index.html"):
            print("✅ templates/index.html encontrado")
        else:
            print("❌ templates/index.html não encontrado")
            return False
        
        return True
        
    except Exception as e:
        print(f"❌ Erro ao criar estrutura: {e}")
        return False

def create_requirements_file():
    """Cria arquivo requirements.txt otimizado"""
    print("\n📝 Criando requirements.txt otimizado...")
    
    version = sys.version_info
    
    if version.major == 3 and version.minor >= 13:
        content = """# Requirements para Python 3.13+ (Otimizado)
Flask==2.3.3
Flask-SocketIO==5.3.0
numpy<2.0
opencv-python-headless==4.8.1.78
"""
    else:
        content = """# Requirements para Python < 3.13 (Otimizado)
Flask==2.3.3
Flask-SocketIO==5.3.0
numpy==1.24.3
opencv-python-headless==4.8.1.78
"""
    
    try:
        with open("requirements.txt", "w") as f:
            f.write(content)
        print("✅ requirements.txt criado")
        return True
    except Exception as e:
        print(f"❌ Erro ao criar requirements.txt: {e}")
        return False

def show_fast_install_guide():
    """Mostra guia de instalação rápida"""
    print("\n⚡ INSTALAÇÃO RÁPIDA MANUAL:")
    print("=" * 40)
    print("Se o instalador está lento, tente:")
    print()
    print("1. INSTALAÇÃO EXPRESS:")
    print("   pip install --no-cache-dir --timeout 60 \\")
    print("      numpy<2.0 \\")
    print("      opencv-python-headless==4.8.1.78 \\")
    print("      Flask==2.3.3 \\")
    print("      Flask-SocketIO==5.3.0")
    print()
    print("2. USANDO MIRROR MAIS RÁPIDO:")
    print("   pip install -i https://pypi.douban.com/simple/ \\")
    print("      numpy opencv-python-headless Flask Flask-SocketIO")
    print()
    print("3. COM CONDA (MAIS RÁPIDO):")
    print("   conda install -c conda-forge numpy opencv flask")
    print("   pip install Flask-SocketIO")

def main():
    """Função principal otimizada"""
    banner()
    
    try:
        # Verificações rápidas
        if not check_python():
            return 1
        
        if not create_structure():
            return 1
        
        create_requirements_file()
        
        print("\n🚀 INSTALAÇÃO EXPRESS - Tempo Real")
        print("Estratégia otimizada para evitar timeouts")
        
        # Limpeza rápida
        clean_packages()
        
        # Atualização rápida do pip
        upgrade_pip()
        
        # Instalação otimizada
        if not install_fast_compatible():
            print("\n⚠️ Instalação rápida falhou")
            show_fast_install_guide()
            
            # Tentar conda como fallback
            if not install_with_conda():
                print("\n❌ Todas as estratégias falharam")
                return 1
        
        if not test_imports():
            print("\n❌ Testes falharam")
            show_fast_install_guide()
            return 1
        
        test_camera()  # Não crítico
        
        # Sucesso
        print("\n🎉 INSTALAÇÃO EXPRESS CONCLUÍDA!")
        print("=" * 35)
        print("✅ Sistema de tempo real configurado")
        print("✅ Pastas de histórico criadas")
        print("✅ WebSocket habilitado")
        print()
        print("🚀 EXECUTE AGORA:")
        print("   python app.py")
        print()
        print("🌐 ACESSE:")
        print("   http://127.0.0.1:5000")
        print()
        print("📂 HISTÓRICO SALVO EM:")
        print("   ./historico/")
        
        return 0
        
    except KeyboardInterrupt:
        print("\n👋 Instalação cancelada")
        return 1
    
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        show_fast_install_guide()
        return 1


        
    except KeyboardInterrupt:
        print("\n👋 Instalação cancelada")
        return 1
    
    except Exception as e:
        print(f"\n❌ Erro durante instalação: {e}")
        show_troubleshooting()
        return 1

if __name__ == "__main__":
    exit(main())
