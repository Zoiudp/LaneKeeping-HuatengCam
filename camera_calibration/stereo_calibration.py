# coding=utf-8
"""
Calibração Estéreo de Câmera
Captura imagens sincronizadas de duas câmeras e calcula parâmetros extrínsecos (R, T)
"""
import cv2
import numpy as np
import mvsdk
import platform
import os
import json
from datetime import datetime


class Camera:
    """Classe para gerenciar uma câmera individual"""
    def __init__(self, DevInfo, name="Camera"):
        self.DevInfo = DevInfo
        self.name = name
        self.hCamera = 0
        self.pFrameBuffer = 0
        self.cap = None
        
    def open(self):
        """Abre e configura a câmera"""
        try:
            self.hCamera = mvsdk.CameraInit(self.DevInfo, -1, -1)
        except mvsdk.CameraException as e:
            print(f"❌ Falha ao inicializar {self.name} ({e.error_code}): {e.message}")
            return False
        
        # Obter capacidades
        self.cap = mvsdk.CameraGetCapability(self.hCamera)
        
        # Verificar se é monocromática
        monoCamera = (self.cap.sIspCapacity.bMonoSensor != 0)
        
        if monoCamera:
            mvsdk.CameraSetIspOutFormat(self.hCamera, mvsdk.CAMERA_MEDIA_TYPE_MONO8)
        else:
            mvsdk.CameraSetIspOutFormat(self.hCamera, mvsdk.CAMERA_MEDIA_TYPE_BGR8)
        
        # Modo contínuo
        mvsdk.CameraSetTriggerMode(self.hCamera, 0)
        
        # Exposição manual - 30ms
        mvsdk.CameraSetAeState(self.hCamera, 0)
        mvsdk.CameraSetExposureTime(self.hCamera, 30 * 1000)
        
        # Alocar buffer
        FrameBufferSize = (self.cap.sResolutionRange.iWidthMax * 
                          self.cap.sResolutionRange.iHeightMax * 
                          (1 if monoCamera else 3))
        self.pFrameBuffer = mvsdk.CameraAlignMalloc(FrameBufferSize, 16)
        
        # Iniciar captura
        mvsdk.CameraPlay(self.hCamera)
        
        print(f"✅ {self.name} inicializada")
        return True
    
    def grab(self):
        """Captura um frame"""
        try:
            pRawData, FrameHead = mvsdk.CameraGetImageBuffer(self.hCamera, 200)
            mvsdk.CameraImageProcess(self.hCamera, pRawData, self.pFrameBuffer, FrameHead)
            mvsdk.CameraReleaseImageBuffer(self.hCamera, pRawData)
            
            if platform.system() == "Windows":
                mvsdk.CameraFlipFrameBuffer(self.pFrameBuffer, FrameHead, 1)
            
            frame_data = (mvsdk.c_ubyte * FrameHead.uBytes).from_address(self.pFrameBuffer)
            frame = np.frombuffer(frame_data, dtype=np.uint8)
            
            channels = 1 if FrameHead.uiMediaType == mvsdk.CAMERA_MEDIA_TYPE_MONO8 else 3
            frame = frame.reshape((FrameHead.iHeight, FrameHead.iWidth, channels))
            
            return frame
        except mvsdk.CameraException as e:
            if e.error_code != mvsdk.CAMERA_STATUS_TIME_OUT:
                print(f"❌ Erro ao capturar {self.name} ({e.error_code}): {e.message}")
            return None
    
    def close(self):
        """Fecha e libera recursos"""
        if self.hCamera > 0:
            mvsdk.CameraUnInit(self.hCamera)
            self.hCamera = 0
        
        if self.pFrameBuffer > 0:
            mvsdk.CameraAlignFree(self.pFrameBuffer)
            self.pFrameBuffer = 0


class StereoCalibration:
    def __init__(self, chessboard_size=(9, 6), square_size=25.0):
        """
        Args:
            chessboard_size: (cols, rows) número de cantos internos
            square_size: tamanho do quadrado em mm
        """
        self.chessboard_size = chessboard_size
        self.square_size = square_size
        
        # Preparar pontos 3D do tabuleiro
        self.objp = np.zeros((chessboard_size[0] * chessboard_size[1], 3), np.float32)
        self.objp[:, :2] = np.mgrid[0:chessboard_size[0], 0:chessboard_size[1]].T.reshape(-1, 2)
        self.objp *= square_size
        
        # Arrays para cada câmera
        self.objpoints = []  # Pontos 3D (compartilhados)
        self.imgpoints_left = []  # Pontos 2D da câmera esquerda
        self.imgpoints_right = []  # Pontos 2D da câmera direita
        
        # Parâmetros intrínsecos (de calibrações monoculares prévias)
        self.camera_matrix_left = None
        self.dist_coeffs_left = None
        self.camera_matrix_right = None
        self.dist_coeffs_right = None
        
        # Parâmetros extrínsecos (resultado da calibração estéreo)
        self.R = None  # Matriz de rotação
        self.T = None  # Vetor de translação
        self.E = None  # Matriz essencial
        self.F = None  # Matriz fundamental
        
        # Parâmetros de retificação
        self.R1 = None
        self.R2 = None
        self.P1 = None
        self.P2 = None
        self.Q = None
        
        self.image_size = None
        
        self.cam_left = None
        self.cam_right = None
    
    def initialize_cameras(self):
        """Inicializa as duas câmeras"""
        DevList = mvsdk.CameraEnumerateDevice()
        nDev = len(DevList)
        
        if nDev < 2:
            print(f"❌ Necessário 2 câmeras, encontradas: {nDev}")
            return False
        
        print("\n📷 Câmeras disponíveis:")
        for i, DevInfo in enumerate(DevList):
            print(f"{i}: {DevInfo.GetFriendlyName()} - {DevInfo.GetPortType()}")
        
        left_idx = int(input("\nSelecione a câmera ESQUERDA: "))
        right_idx = int(input("Selecione a câmera DIREITA: "))
        
        self.cam_left = Camera(DevList[left_idx], "Câmera Esquerda")
        self.cam_right = Camera(DevList[right_idx], "Câmera Direita")
        
        if not self.cam_left.open():
            return False
        if not self.cam_right.open():
            return False
        
        print("\n✅ Ambas as câmeras inicializadas")
        return True
    
    def load_monocular_calibrations(self, left_file, right_file):
        """Carrega calibrações monoculares prévias"""
        try:
            with open(left_file, 'r') as f:
                data_left = json.load(f)
            with open(right_file, 'r') as f:
                data_right = json.load(f)
            
            self.camera_matrix_left = np.array(data_left['camera_matrix'])
            self.dist_coeffs_left = np.array(data_left['distortion_coefficients'])
            self.camera_matrix_right = np.array(data_right['camera_matrix'])
            self.dist_coeffs_right = np.array(data_right['distortion_coefficients'])
            
            print(f"✅ Calibrações monoculares carregadas")
            print(f"   Esquerda: {left_file}")
            print(f"   Direita: {right_file}")
            return True
        except Exception as e:
            print(f"❌ Erro ao carregar calibrações: {e}")
            return False
    
    def capture_stereo_images(self, num_images=20, save_dir='stereo_calibration_images'):
        """Captura pares de imagens sincronizadas"""
        os.makedirs(save_dir, exist_ok=True)
        os.makedirs(os.path.join(save_dir, 'left'), exist_ok=True)
        os.makedirs(os.path.join(save_dir, 'right'), exist_ok=True)
        
        print("\n" + "="*60)
        print("🎯 CAPTURA DE PARES ESTÉREO")
        print("="*60)
        print(f"Tabuleiro: {self.chessboard_size[0]}x{self.chessboard_size[1]} cantos internos")
        print(f"Tamanho do quadrado: {self.square_size}mm")
        print(f"Meta: {num_images} pares de imagens")
        print("\n⚠️ IMPORTANTE: O tabuleiro deve ser visível em AMBAS as câmeras!")
        print("\nControles:")
        print("  ESPAÇO - Capturar par (quando detectado em ambas)")
        print("  'r'    - Reiniciar captura")
        print("  'q'    - Sair")
        print("="*60 + "\n")
        
        captured_count = 0
        
        while captured_count < num_images:
            frame_left = self.cam_left.grab()
            frame_right = self.cam_right.grab()
            
            if frame_left is None or frame_right is None:
                continue
            
            # Converter para escala de cinza
            gray_left = cv2.cvtColor(frame_left, cv2.COLOR_BGR2GRAY) if len(frame_left.shape) == 3 else frame_left
            gray_right = cv2.cvtColor(frame_right, cv2.COLOR_BGR2GRAY) if len(frame_right.shape) == 3 else frame_right
            
            # Detectar cantos em ambas as imagens
            ret_left, corners_left = cv2.findChessboardCorners(
                gray_left, self.chessboard_size,
                cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
            )
            
            ret_right, corners_right = cv2.findChessboardCorners(
                gray_right, self.chessboard_size,
                cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
            )
            
            # Preparar visualização
            display_left = frame_left.copy() if len(frame_left.shape) == 3 else cv2.cvtColor(frame_left, cv2.COLOR_GRAY2BGR)
            display_right = frame_right.copy() if len(frame_right.shape) == 3 else cv2.cvtColor(frame_right, cv2.COLOR_GRAY2BGR)
            
            both_detected = ret_left and ret_right
            
            # Desenhar cantos se detectados
            if ret_left:
                corners_left = cv2.cornerSubPix(
                    gray_left, corners_left, (11, 11), (-1, -1),
                    criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                )
                cv2.drawChessboardCorners(display_left, self.chessboard_size, corners_left, ret_left)
            
            if ret_right:
                corners_right = cv2.cornerSubPix(
                    gray_right, corners_right, (11, 11), (-1, -1),
                    criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                )
                cv2.drawChessboardCorners(display_right, self.chessboard_size, corners_right, ret_right)
            
            # Texto de status
            if both_detected:
                status = "DETECTADO EM AMBAS - Pressione ESPACO"
                color = (0, 255, 0)
            else:
                status_parts = []
                if not ret_left:
                    status_parts.append("Esq")
                if not ret_right:
                    status_parts.append("Dir")
                status = f"NAO DETECTADO: {', '.join(status_parts)}"
                color = (0, 0, 255)
            
            cv2.putText(display_left, "ESQUERDA", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            cv2.putText(display_right, "DIREITA", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (255, 255, 0), 2)
            
            cv2.putText(display_left, status, (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            cv2.putText(display_right, status, (10, 60), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.6, color, 2)
            
            # Contador
            counter_text = f"Capturadas: {captured_count}/{num_images}"
            cv2.putText(display_left, counter_text, 
                       (10, display_left.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            cv2.putText(display_right, counter_text, 
                       (10, display_right.shape[0] - 10), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 255), 2)
            
            # Mostrar imagens lado a lado
            display_left_resized = cv2.resize(display_left, (640, 480))
            display_right_resized = cv2.resize(display_right, (640, 480))
            combined = np.hstack([display_left_resized, display_right_resized])
            
            cv2.imshow("Calibracao Estereo", combined)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' ') and both_detected:
                # Capturar par de imagens
                self.objpoints.append(self.objp)
                self.imgpoints_left.append(corners_left)
                self.imgpoints_right.append(corners_right)
                
                # Salvar imagens
                cv2.imwrite(os.path.join(save_dir, 'left', f'left_{captured_count:02d}.png'), frame_left)
                cv2.imwrite(os.path.join(save_dir, 'right', f'right_{captured_count:02d}.png'), frame_right)
                
                captured_count += 1
                print(f"✅ Par {captured_count}/{num_images} capturado")
                
            elif key == ord('r'):
                # Reiniciar
                self.objpoints.clear()
                self.imgpoints_left.clear()
                self.imgpoints_right.clear()
                captured_count = 0
                print("🔄 Captura reiniciada")
                
            elif key == ord('q'):
                print("❌ Captura cancelada")
                cv2.destroyAllWindows()
                return False
        
        cv2.destroyAllWindows()
        
        self.image_size = (gray_left.shape[1], gray_left.shape[0])
        
        print(f"\n✅ {captured_count} pares capturados com sucesso!")
        return True
    
    def calibrate_stereo(self):
        """Realiza calibração estéreo"""
        if len(self.objpoints) == 0:
            print("❌ Nenhum par de imagens capturado")
            return False
        
        print("\n" + "="*60)
        print("🔬 CALCULANDO CALIBRAÇÃO ESTÉREO...")
        print("="*60)
        
        # Se não houver calibrações monoculares, realizar calibração completa
        if self.camera_matrix_left is None or self.camera_matrix_right is None:
            print("⚠️ Calibrações monoculares não encontradas. Realizando calibração completa...")
            
            # Calibração monocular da câmera esquerda
            ret_left, self.camera_matrix_left, self.dist_coeffs_left, _, _ = cv2.calibrateCamera(
                self.objpoints, self.imgpoints_left, self.image_size, None, None
            )
            
            # Calibração monocular da câmera direita
            ret_right, self.camera_matrix_right, self.dist_coeffs_right, _, _ = cv2.calibrateCamera(
                self.objpoints, self.imgpoints_right, self.image_size, None, None
            )
            
            print(f"✅ Calibração monocular esquerda: erro = {ret_left:.4f}")
            print(f"✅ Calibração monocular direita: erro = {ret_right:.4f}")
        
        # Calibração estéreo
        flags = cv2.CALIB_FIX_INTRINSIC  # Fixar parâmetros intrínsecos se já foram calibrados
        
        ret, _, _, _, _, self.R, self.T, self.E, self.F = cv2.stereoCalibrate(
            self.objpoints,
            self.imgpoints_left,
            self.imgpoints_right,
            self.camera_matrix_left,
            self.dist_coeffs_left,
            self.camera_matrix_right,
            self.dist_coeffs_right,
            self.image_size,
            criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 1e-6),
            flags=flags
        )
        
        if not ret:
            print("❌ Falha na calibração estéreo")
            return False
        
        print(f"\n✅ Calibração estéreo concluída!")
        print(f"📊 Erro RMS: {ret:.4f}")
        print("\n🔄 Matriz de Rotação (R):")
        print(self.R)
        print("\n📏 Vetor de Translação (T) [mm]:")
        print(self.T.flatten())
        print(f"\n📐 Distância entre câmeras (baseline): {np.linalg.norm(self.T):.2f} mm")
        
        # Calcular retificação estéreo
        self.R1, self.R2, self.P1, self.P2, self.Q, _, _ = cv2.stereoRectify(
            self.camera_matrix_left,
            self.dist_coeffs_left,
            self.camera_matrix_right,
            self.dist_coeffs_right,
            self.image_size,
            self.R,
            self.T,
            alpha=0  # 0 = crop para remover pixels inválidos
        )
        
        print("\n✅ Retificação estéreo calculada")
        
        return True
    
    def save_calibration(self, filename='stereo_calibration.json'):
        """Salva parâmetros de calibração estéreo"""
        if self.R is None or self.T is None:
            print("❌ Nenhuma calibração para salvar")
            return False
        
        calib_data = {
            'calibration_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'chessboard_size': self.chessboard_size,
            'square_size': self.square_size,
            'image_size': self.image_size,
            'num_image_pairs': len(self.objpoints),
            
            # Parâmetros intrínsecos
            'camera_matrix_left': self.camera_matrix_left.tolist(),
            'distortion_coefficients_left': self.dist_coeffs_left.tolist(),
            'camera_matrix_right': self.camera_matrix_right.tolist(),
            'distortion_coefficients_right': self.dist_coeffs_right.tolist(),
            
            # Parâmetros extrínsecos
            'rotation_matrix': self.R.tolist(),
            'translation_vector': self.T.tolist(),
            'essential_matrix': self.E.tolist(),
            'fundamental_matrix': self.F.tolist(),
            'baseline_mm': float(np.linalg.norm(self.T)),
            
            # Parâmetros de retificação
            'rectification_left': self.R1.tolist(),
            'rectification_right': self.R2.tolist(),
            'projection_left': self.P1.tolist(),
            'projection_right': self.P2.tolist(),
            'disparity_to_depth_matrix': self.Q.tolist()
        }
        
        with open(filename, 'w') as f:
            json.dump(calib_data, f, indent=4)
        
        print(f"\n💾 Calibração estéreo salva em: {filename}")
        return True
    
    def test_rectification(self):
        """Testa retificação estéreo em tempo real"""
        print("\n" + "="*60)
        print("🔍 TESTE DE RETIFICAÇÃO ESTÉREO")
        print("="*60)
        print("Linhas horizontais devem estar alinhadas entre as duas imagens")
        print("Controles:")
        print("  'q' - Sair")
        print("="*60 + "\n")
        
        # Calcular mapas de retificação
        map1_left, map2_left = cv2.initUndistortRectifyMap(
            self.camera_matrix_left, self.dist_coeffs_left, self.R1, self.P1,
            self.image_size, cv2.CV_16SC2
        )
        
        map1_right, map2_right = cv2.initUndistortRectifyMap(
            self.camera_matrix_right, self.dist_coeffs_right, self.R2, self.P2,
            self.image_size, cv2.CV_16SC2
        )
        
        while True:
            frame_left = self.cam_left.grab()
            frame_right = self.cam_right.grab()
            
            if frame_left is None or frame_right is None:
                continue
            
            # Aplicar retificação
            rectified_left = cv2.remap(frame_left, map1_left, map2_left, cv2.INTER_LINEAR)
            rectified_right = cv2.remap(frame_right, map1_right, map2_right, cv2.INTER_LINEAR)
            
            # Redimensionar para visualização
            rect_left_resized = cv2.resize(rectified_left, (640, 480))
            rect_right_resized = cv2.resize(rectified_right, (640, 480))
            
            # Combinar lado a lado
            combined = np.hstack([rect_left_resized, rect_right_resized])
            
            # Desenhar linhas horizontais para verificar alinhamento
            h = combined.shape[0]
            for y in range(0, h, 40):
                cv2.line(combined, (0, y), (combined.shape[1], y), (0, 255, 0), 1)
            
            cv2.putText(combined, "Esquerda Retificada", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            cv2.putText(combined, "Direita Retificada", (660, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 0.7, (255, 255, 0), 2)
            
            cv2.imshow("Teste de Retificacao Estereo", combined)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cv2.destroyAllWindows()
    
    def cleanup(self):
        """Libera recursos das câmeras"""
        if self.cam_left:
            self.cam_left.close()
        if self.cam_right:
            self.cam_right.close()


def main():
    print("="*60)
    print("🎯 CALIBRAÇÃO ESTÉREO DE CÂMERAS")
    print("="*60)
    
    # Parâmetros do tabuleiro
    print("\n⚙️ Configuração do tabuleiro de xadrez:")
    cols = int(input("Número de cantos internos (colunas) [padrão: 9]: ") or "9")
    rows = int(input("Número de cantos internos (linhas) [padrão: 6]: ") or "6")
    square_size = float(input("Tamanho do quadrado em mm [padrão: 25.0]: ") or "25.0")
    num_images = int(input("Número de pares de imagens [padrão: 20]: ") or "20")
    
    calib = StereoCalibration(
        chessboard_size=(cols, rows),
        square_size=square_size
    )
    
    try:
        # Inicializar câmeras
        if not calib.initialize_cameras():
            return
        
        # Opcional: carregar calibrações monoculares prévias
        use_mono = input("\n📂 Usar calibrações monoculares prévias? (s/n): ")
        if use_mono.lower() == 's':
            left_file = input("Arquivo da câmera esquerda: ")
            right_file = input("Arquivo da câmera direita: ")
            calib.load_monocular_calibrations(left_file, right_file)
        
        # Capturar pares de imagens
        if not calib.capture_stereo_images(num_images=num_images):
            return
        
        # Realizar calibração estéreo
        if not calib.calibrate_stereo():
            return
        
        # Salvar calibração
        calib.save_calibration('stereo_calibration.json')
        
        # Testar retificação
        test = input("\n🔍 Deseja testar a retificação estéreo? (s/n): ")
        if test.lower() == 's':
            calib.test_rectification()
        
        print("\n✅ Processo de calibração estéreo concluído com sucesso!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Processo interrompido pelo usuário")
    finally:
        calib.cleanup()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
