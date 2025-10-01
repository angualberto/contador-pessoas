import os
import sys
import subprocess
import sqlite3
import time
from datetime import datetime
from flask import Flask, render_template, Response, jsonify
import logging

# --- SISTEMA DE INSTALAÇÃO DE DEPENDÊNCIAS ---
def install_package(package):
    """Instala um pacote usando pip."""
    try:
        subprocess.check_call([sys.executable, "-m", "pip", "install", package])
        return True
    except subprocess.CalledProcessError:
        return False

def check_and_install_dependencies():
    """Verifica e instala as dependências necessárias."""
    dependencies = {
        'cv2': 'opencv-python',
        'numpy': 'numpy',
        'flask': 'Flask'
    }
    
    missing_packages = []
    
    for module_name, pip_name in dependencies.items():
        try:
            __import__(module_name)
            print(f"✅ {module_name} já está instalado")
        except ImportError:
            print(f"❌ {module_name} não encontrado")
            missing_packages.append(pip_name)
    
    if missing_packages:
        print(f"📦 Instalando pacotes necessários: {', '.join(missing_packages)}")
        
        # Atualizar pip primeiro
        try:
            subprocess.check_call([sys.executable, "-m", "pip", "install", "--upgrade", "pip"])
            print("✅ pip atualizado com sucesso")
        except:
            print("⚠️ Não foi possível atualizar o pip, continuando...")
        
        # Instalar pacotes compatíveis com Python 3.13
        for package in missing_packages:
            if package == 'numpy':
                # Para Python 3.13, usar versão mais recente
                if sys.version_info >= (3, 13):
                    success = install_package('numpy>=1.26.0')
                else:
                    success = install_package('numpy==1.24.3')
            elif package == 'opencv-python':
                success = install_package('opencv-python>=4.8.0')
            else:
                success = install_package(package)
            
            if success:
                print(f"✅ {package} instalado com sucesso")
            else:
                print(f"❌ Falha ao instalar {package}")
                print(f"💡 Tente instalar manualmente: pip install {package}")
                return False
        
        print("🔄 Reiniciando para carregar as novas dependências...")
        os.execv(sys.executable, ['python'] + sys.argv)
    
    return True

# Verificar dependências antes de importar
if __name__ == '__main__':
    print("🔍 Verificando dependências...")
    if not check_and_install_dependencies():
        print("❌ Erro ao instalar dependências. Encerrando...")
        sys.exit(1)

# Agora importar as dependências
try:
    import cv2
    import numpy as np
    print("✅ OpenCV e NumPy carregados com sucesso")
except ImportError as e:
    print(f"❌ Erro ao importar dependências: {e}")
    print("💡 Tente executar: pip install opencv-python numpy Flask")
    sys.exit(1)

# --- CONFIGURAÇÃO E CONSTANTES ---
DATABASE_FILE = 'contador_pessoas.db'
# A LINHA DE CONTAGEM deve ser ajustada para a resolução da sua câmera.
# Usamos 400 para uma resolução 640x480 como exemplo.
# Se a sua câmera for 720p (1280x720), use 360
LINE_Y_POS = 400 
# Distância mínima que a pessoa precisa atravessar a linha para ser contada
MIN_MOVEMENT_THRESHOLD = 50 

# Configurar logging
logging.basicConfig(level=logging.INFO, format='%(asctime)s - %(message)s')
logger = logging.getLogger(__name__)

# Variáveis globais para contagem e controle
current_count = 0
total_in = 0
total_out = 0
# Dicionário para rastrear pessoas: {ID: (coord_y_inicial, time_of_entry)}
person_tracker = {}
next_person_id = 0
last_update_time = time.time() # Para controle de histórico

# Configuração do Flask
app = Flask(__name__)

# --- FUNÇÕES DO BANCO DE DADOS ---

def setup_database():
    """Configura o banco de dados e a tabela de histórico."""
    try:
        conn = sqlite3.connect(DATABASE_FILE)
        cursor = conn.cursor()
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                timestamp DATETIME,
                event_type TEXT NOT NULL, -- 'IN' ou 'OUT'
                count_in INTEGER,
                count_out INTEGER
            )
        ''')
        conn.commit()
        conn.close()
        logger.info("✅ Banco de dados configurado.")
        return True
    except Exception as e:
        logger.error(f"❌ Erro ao configurar banco de dados: {e}")
        return False

def save_event(event_type):
    """Salva o evento de entrada ou saída no histórico."""
    global total_in, total_out
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    
    timestamp = datetime.now().strftime('%Y-%m-%d %H:%M:%S')
    cursor.execute('''
        INSERT INTO history (timestamp, event_type, count_in, count_out)
        VALUES (?, ?, ?, ?)
    ''', (timestamp, event_type, total_in, total_out))
    
    conn.commit()
    conn.close()
    logger.info(f"💾 Evento '{event_type}' salvo no histórico.")

def load_history():
    """Carrega o histórico completo do banco de dados."""
    conn = sqlite3.connect(DATABASE_FILE)
    cursor = conn.cursor()
    cursor.execute('SELECT timestamp, event_type, count_in, count_out FROM history ORDER BY id DESC LIMIT 50')
    history_data = cursor.fetchall()
    conn.close()
    
    # Formata os dados para o JSON do frontend
    history_list = []
    for row in history_data:
        history_list.append({
            'timestamp': row[0],
            'event': 'ENTRADA' if row[1] == 'IN' else 'SAÍDA',
            'in': row[2],
            'out': row[3]
        })
    return history_list

# --- FUNÇÃO DE PROCESSAMENTO DE VÍDEO (NÚCLEO DO SISTEMA) ---

def process_frame(frame, face_cascade):
    """
    Processa o frame para detectar pessoas e realizar a contagem de tráfego.
    """
    global current_count, total_in, total_out, person_tracker, next_person_id, last_update_time

    # 1. Pré-processamento
    gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
    
    # 2. Detecção de Pessoas (usando o detector de face como PROXY para pessoas)
    # Em um sistema real, você usaria um detector de corpos (HOG/SSD)
    faces = face_cascade.detectMultiScale(
        gray,
        scaleFactor=1.1,
        minNeighbors=5,
        minSize=(100, 100) # Aumentado para detectar melhor o "corpo" ou pessoa inteira
    )
    
    # Lista de IDs que foram detectados no frame atual
    current_ids = []

    for (x, y, w, h) in faces:
        center_y = y + h // 2
        
        # 3. Rastreamento (simples: apenas verifica se já existe uma pessoa próxima)
        # Tenta associar a detecção atual a um ID rastreado
        match_id = -1
        min_dist = float('inf')
        
        for p_id, (p_center_y, _) in person_tracker.items():
            dist = abs(center_y - p_center_y)
            if dist < MIN_MOVEMENT_THRESHOLD * 2 and dist < min_dist:
                min_dist = dist
                match_id = p_id
        
        # Se for uma nova pessoa
        if match_id == -1:
            match_id = next_person_id
            person_tracker[match_id] = (center_y, time.time())
            next_person_id += 1
            logger.debug(f"Novo ID detectado: {match_id}")

        current_ids.append(match_id)
        
        # Atualiza a posição do rastreador
        initial_y, _ = person_tracker[match_id]
        person_tracker[match_id] = (center_y, time.time())
        
        # 4. Lógica de Contagem
        # A pessoa só é contada se atravessar a linha e sua posição INICIAL era do outro lado.
        
        # Pessoa vindo de CIMA para BAIXO (Entrada)
        if center_y > LINE_Y_POS and initial_y < LINE_Y_POS - MIN_MOVEMENT_THRESHOLD:
            total_in += 1
            current_count += 1
            save_event('IN')
            logger.info(f"🚪➡️ ENTRADA detectada! Total presentes: {current_count}")
            # Resetamos o rastreamento após a contagem
            person_tracker.pop(match_id, None)
            
        # Pessoa vindo de BAIXO para CIMA (Saída)
        elif center_y < LINE_Y_POS and initial_y > LINE_Y_POS + MIN_MOVEMENT_THRESHOLD:
            total_out += 1
            current_count -= 1
            save_event('OUT')
            logger.info(f"🚪⬅️ SAÍDA detectada! Total presentes: {current_count}")
            # Resetamos o rastreamento após a contagem
            person_tracker.pop(match_id, None)

        # 5. Desenhar na Tela
        cv2.rectangle(frame, (x, y), (x + w, y + h), (0, 255, 0), 2)
        cv2.putText(frame, f'Pessoa {match_id}', (x, y - 10),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 255), 2)
        
        # Mostrar direção do movimento
        if match_id in person_tracker:
            if center_y > LINE_Y_POS:
                cv2.putText(frame, 'DENTRO', (x, y + h + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
            else:
                cv2.putText(frame, 'FORA', (x, y + h + 20),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)
        
    # Limpa rastreadores antigos que não foram detectados por um tempo
    for p_id in list(person_tracker.keys()):
        if p_id not in current_ids and (time.time() - person_tracker[p_id][1]) > 3: # 3 segundos
             person_tracker.pop(p_id, None)

    # 6. Desenhar a Linha de Contagem e Status
    cv2.line(frame, (0, LINE_Y_POS), (frame.shape[1], LINE_Y_POS), (0, 0, 255), 3)
    cv2.putText(frame, 'LINHA DE CONTAGEM (ENTRADA/SAIDA)', (10, LINE_Y_POS - 10),
                cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)

    # Adicionar setas indicativas
    cv2.arrowedLine(frame, (50, LINE_Y_POS - 30), (50, LINE_Y_POS - 10), (0, 255, 0), 3)
    cv2.putText(frame, 'ENTRADA', (60, LINE_Y_POS - 15),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 255, 0), 2)
    
    cv2.arrowedLine(frame, (150, LINE_Y_POS + 10), (150, LINE_Y_POS + 30), (0, 0, 255), 3)
    cv2.putText(frame, 'SAIDA', (160, LINE_Y_POS + 25),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (0, 0, 255), 2)

    # Status principal
    status_text = f"PRESENTE: {current_count} | ENTRADAS: {total_in} | SAIDAS: {total_out}"
    cv2.putText(frame, status_text, (10, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 255), 2)
    
    # Timestamp
    timestamp = datetime.now().strftime('%H:%M:%S')
    cv2.putText(frame, f"Horario: {timestamp}", (frame.shape[1] - 200, 30),
                cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)

    return frame

def generate_frames():
    """Loop principal para capturar e enviar o vídeo por streaming."""
    # Verificar se o OpenCV está funcionando
    try:
        # O detector de face será usado como proxy para a detecção de pessoas.
        face_cascade = cv2.CascadeClassifier(cv2.data.haarcascades + 'haarcascade_frontalface_default.xml')
        
        if face_cascade.empty():
            logger.error("❌ Não foi possível carregar o classificador de faces")
            # Frame de erro
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, 'ERRO: CLASSIFICADOR NAO CARREGADO', (50, 240),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.8, (0, 0, 255), 2)
            ret, buffer = cv2.imencode('.jpg', error_frame)
            frame_bytes = buffer.tobytes()
            while True:
                yield (b'--frame\r\n'
                       b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                time.sleep(1)
    except Exception as e:
        logger.error(f"❌ Erro ao inicializar OpenCV: {e}")
        error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(error_frame, f'ERRO OPENCV: {str(e)[:30]}', (50, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
        ret, buffer = cv2.imencode('.jpg', error_frame)
        frame_bytes = buffer.tobytes()
        while True:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1)
    
    # Tentar múltiplas câmeras
    cap = None
    for camera_id in range(5):
        try:
            test_cap = cv2.VideoCapture(camera_id)
            if test_cap.isOpened():
                ret, frame = test_cap.read()
                if ret:
                    cap = test_cap
                    logger.info(f"✅ Câmera {camera_id} inicializada com sucesso")
                    break
                else:
                    test_cap.release()
        except Exception as e:
            logger.warning(f"⚠️ Erro ao testar câmera {camera_id}: {e}")
            continue
    
    if cap is None:
        logger.error("❌ Nenhuma câmera disponível")
        # Frame de erro
        error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
        cv2.putText(error_frame, 'CAMERA NAO DISPONIVEL', (150, 240),
                   cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 0, 255), 2)
        cv2.putText(error_frame, 'Verifique se a camera esta conectada', (80, 280),
                   cv2.FONT_HERSHEY_SIMPLEX, 0.6, (255, 255, 255), 1)
        ret, buffer = cv2.imencode('.jpg', error_frame)
        frame_bytes = buffer.tobytes()
        while True:
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1)
    
    # Configurar resolução
    try:
        cap.set(cv2.CAP_PROP_FRAME_WIDTH, 640)
        cap.set(cv2.CAP_PROP_FRAME_HEIGHT, 480)
        cap.set(cv2.CAP_PROP_FPS, 30)
    except Exception as e:
        logger.warning(f"⚠️ Não foi possível configurar propriedades da câmera: {e}")
    
    logger.info("🎥 Iniciando captura de vídeo...")

    frame_count = 0
    while True:
        try:
            ret, frame = cap.read()
            if not ret:
                logger.error("Falha ao ler frame da câmera.")
                break

            frame_count += 1
            
            # Inverter horizontalmente para melhor UX (espelhado)
            frame = cv2.flip(frame, 1)

            # Processar o frame
            processed_frame = process_frame(frame, face_cascade)
            
            # Adicionar contador de frames
            cv2.putText(processed_frame, f"Frame: {frame_count}", (10, processed_frame.shape[0] - 10),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.4, (255, 255, 255), 1)

            # Codificar o frame como JPEG para streaming
            ret, buffer = cv2.imencode('.jpg', processed_frame, [cv2.IMWRITE_JPEG_QUALITY, 85])
            frame_bytes = buffer.tobytes()

            # Enviar o frame usando Multi-part HTTP (padrão para streaming de vídeo web)
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
                   
        except Exception as e:
            logger.error(f"❌ Erro durante processamento do frame: {e}")
            # Frame de erro
            error_frame = np.zeros((480, 640, 3), dtype=np.uint8)
            cv2.putText(error_frame, f'ERRO: {str(e)[:40]}', (50, 240),
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 0, 255), 2)
            ret, buffer = cv2.imencode('.jpg', error_frame)
            frame_bytes = buffer.tobytes()
            yield (b'--frame\r\n'
                   b'Content-Type: image/jpeg\r\n\r\n' + frame_bytes + b'\r\n')
            time.sleep(1)

    cap.release()

# --- ROTAS DO FLASK ---

@app.route('/')
def index():
    """Página inicial com o vídeo e os dados em tempo real."""
    return render_template('index.html')

@app.route('/video_feed')
def video_feed():
    """Rota para o streaming de vídeo (Motion JPEG)."""
    return Response(generate_frames(),
                    mimetype='multipart/x-mixed-replace; boundary=frame')

@app.route('/status')
def status():
    """Endpoint para o frontend buscar a contagem atual."""
    global current_count, total_in, total_out
    return jsonify({
        'current_count': max(0, current_count),  # Não permitir valores negativos
        'total_in': total_in,
        'total_out': total_out,
        'timestamp': datetime.now().strftime('%H:%M:%S'),
        'active_trackers': len(person_tracker)
    })

@app.route('/history_data')
def history_data():
    """Endpoint para o frontend buscar o histórico."""
    history = load_history()
    return jsonify(history)

@app.route('/reset_count', methods=['POST'])
def reset_count():
    """Endpoint para resetar a contagem atual (manter histórico)."""
    global current_count
    current_count = 0
    logger.info("🔄 Contagem atual resetada")
    return jsonify({'status': 'success', 'message': 'Contagem resetada'})

@app.route('/system_info')
def system_info():
    """Informações do sistema."""
    try:
        opencv_version = cv2.__version__
        numpy_version = np.__version__
    except:
        opencv_version = "N/A"
        numpy_version = "N/A"
    
    return jsonify({
        'database_file': DATABASE_FILE,
        'line_position': LINE_Y_POS,
        'movement_threshold': MIN_MOVEMENT_THRESHOLD,
        'active_trackers': len(person_tracker),
        'next_person_id': next_person_id,
        'python_version': sys.version,
        'opencv_version': opencv_version,
        'numpy_version': numpy_version
    })

# --- EXECUÇÃO ---

if __name__ == '__main__':
    print("🚀 Iniciando Sistema de Contador de Pessoas")
    print(f"🐍 Python {sys.version}")
    
    # Criar diretório se não existir
    os.makedirs('templates', exist_ok=True)
    
    if not setup_database():
        print("❌ Erro ao configurar banco de dados. Encerrando...")
        sys.exit(1)
    
    logger.info("🌐 Iniciando servidor Flask...")
    logger.info("📱 Acesse: http://127.0.0.1:5000")
    logger.info("🎥 Certifique-se de que sua câmera está conectada")
    
    try:
        # O threaded=False é importante para evitar problemas com o OpenCV
        app.run(host='0.0.0.0', port=5000, debug=False, threaded=False)
    except KeyboardInterrupt:
        logger.info("👋 Sistema encerrado pelo usuário")
    except Exception as e:
        logger.error(f"❌ Erro no servidor: {e}")
        print("💡 Verifique se todas as dependências estão instaladas corretamente")
