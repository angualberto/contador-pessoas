# 🚪 Sistema Contador de Pessoas em Tempo Real

Sistema completo de contagem de tráfego de pessoas usando visão computacional e interface web em tempo real.

## 🎯 Características

- **📹 Streaming de Vídeo em Tempo Real**: Interface web com vídeo ao vivo
- **🧠 Detecção Inteligente**: Rastreamento de pessoas usando OpenCV
- **📊 Contagem Automática**: Entrada/saída baseada em linha virtual
- **💾 Banco de Dados**: Histórico completo em SQLite
- **📱 Interface Responsiva**: Design moderno e adaptável
- **⚡ Tempo Real**: Atualizações instantâneas via AJAX

## 🚀 Como Executar

### Opção 1: Instalador Automático (Recomendado)
```bash
cd contador_pessoas
python install.py
python app.py
```

### Opção 2: Instalação Manual

#### Para Python 3.13+:
```bash
pip install --upgrade pip setuptools wheel
pip install numpy>=1.26.0 --no-cache-dir
pip install opencv-python>=4.8.0 --no-cache-dir  
pip install Flask>=2.3.0
```

#### Para Python < 3.13:
```bash
pip install Flask==2.3.3
pip install opencv-python==4.8.1.78
pip install numpy==1.24.3
```

### Opção 3: Com Ambiente Virtual (Mais Seguro)
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# ou
venv\Scripts\activate     # Windows

pip install --upgrade pip
pip install numpy opencv-python Flask
```

### Opção 4: Com Conda
```bash
conda install flask opencv numpy
```

## 🔧 Solução de Problemas

### ❌ Erro NumPy/OpenCV Compatibility
**Problema**: `_ARRAY_API not found` ou `numpy.core.multiarray failed to import`

**Causa**: Incompatibilidade entre NumPy 2.x e OpenCV compilado para NumPy 1.x

**Solução**:
```bash
# 1. Limpar pacotes conflitantes
pip uninstall opencv-python opencv-python-headless numpy -y

# 2. Instalar versões compatíveis
pip install numpy<2.0 --no-cache-dir
pip install opencv-python==4.8.1.78 --no-cache-dir
pip install Flask>=2.3.0

# 3. Ou usar o instalador automático
python install.py
```

### Erro com Python 3.13
Se encontrar erros como "Cannot import 'setuptools.build_meta'":

1. **Atualizar ferramentas de build**:
   ```bash
   pip install --upgrade pip setuptools wheel
   ```

2. **Usar versões específicas**:
   ```bash
   pip install numpy<2.0 --no-cache-dir  # IMPORTANTE: evitar NumPy 2.x
   pip install opencv-python-headless>=4.8.0  # Alternativa sem GUI
   ```

3. **Usar ambiente virtual limpo**:
   ```bash
   python -m venv venv_contador
   source venv_contador/bin/activate
   pip install numpy<2.0 opencv-python==4.8.1.78 Flask
   ```

### Problemas com OpenCV
- **Erro de importação**: Tente `pip install opencv-python-headless==4.8.1.78`
- **Câmera não detectada**: Verifique se webcam está conectada
- **Erro de codec**: Instale codecs do sistema: `sudo apt install ffmpeg` (Linux)
- **Conflito NumPy**: Use sempre `numpy<2.0` com OpenCV

### Problemas com NumPy
- **Python 3.13**: Use `numpy<2.0` para compatibilidade com OpenCV
- **Erro de compilação**: Use wheel pré-compilado: `pip install numpy --only-binary=numpy`
- **Conflito de versão**: Desinstale e reinstale: `pip uninstall numpy -y && pip install numpy<2.0`

## 🎮 Como Usar

1. **Posicionamento da Câmera**: 
   - Posicione a câmera de forma que pessoas passem pela linha vermelha
   - A linha aparece na metade da tela (ajustável no código)

2. **Contagem Automática**:
   - **Entrada**: Pessoa cruza de cima para baixo
   - **Saída**: Pessoa cruza de baixo para cima
   - Cada pessoa recebe um ID único de rastreamento

3. **Interface Web**:
   - **Vídeo ao vivo** com overlays informativos
   - **Contadores** atualizados em tempo real
   - **Histórico** de todos os eventos
   - **Controles** para resetar e tela cheia

## 📊 Funcionalidades

### Backend (Python + Flask + OpenCV)
- ✅ Detecção de pessoas via Haar Cascades
- ✅ Rastreamento básico por ID
- ✅ Lógica de contagem bidirecional
- ✅ Banco SQLite para persistência
- ✅ API REST para dados em tempo real
- ✅ Streaming MJPEG para vídeo
- ✅ Compatibilidade Python 3.6-3.13

### Frontend (HTML + CSS + JavaScript)
- ✅ Interface moderna e responsiva
- ✅ Atualizações AJAX em tempo real
- ✅ Histórico visual de eventos
- ✅ Controles interativos
- ✅ Animações e feedback visual
- ✅ Suporte mobile

## 🔧 Configuração

### Ajustar Linha de Contagem
No arquivo `app.py`, modifique:
```python
LINE_Y_POS = 400  # Posição Y da linha (pixels)
```

### Ajustar Sensibilidade
```python
MIN_MOVEMENT_THRESHOLD = 50  # Distância mínima para contagem
```

### Configurar Câmera
```python
cap = cv2.VideoCapture(0)  # 0 = câmera padrão, 1 = segunda câmera
```

## 📁 Estrutura dos Arquivos
```
contador_pessoas/
├── app.py                 # Aplicação principal Flask + OpenCV
├── install.py            # Instalador automático de dependências  
├── requirements.txt      # Lista de dependências
├── README.md            # Este arquivo
├── templates/
│   └── index.html       # Interface web principal
├── contador_pessoas.db  # Banco SQLite (criado automaticamente)
└── venv/               # Ambiente virtual (opcional)
```

## 📋 Requisitos do Sistema

- **Python**: 3.6 ou superior (testado até 3.13)
- **Câmera**: Webcam USB ou câmera integrada
- **Sistema**: Windows, Linux ou macOS
- **Memória**: Mínimo 2GB RAM
- **Navegador**: Chrome, Firefox, Safari ou Edge

## 🆘 Suporte

Se encontrar problemas:

1. **Execute o instalador**: `python install.py`
2. **Verifique logs**: Os erros aparecem no terminal
3. **Teste câmera**: Verifique se funciona em outros aplicativos
4. **Versões**: Use `pip list` para ver pacotes instalados
5. **Ambiente virtual**: Sempre recomendado para evitar conflitos

## 📈 Melhorias Futuras

- [ ] Detecção de pessoas mais avançada (YOLO/SSD)
- [ ] Interface de administração
- [ ] Relatórios em PDF
- [ ] Alertas por email/WhatsApp
- [ ] Múltiplas câmeras
- [ ] Reconhecimento facial
- [ ] API REST completa
- [ ] Dashboard analytics

