# coding=utf-8
"""
Calibração Monocular de Câmera
Captura imagens de tabuleiro de xadrez e calcula matriz intrínseca e coeficientes de distorção
"""
import cv2
import numpy as np
import mvsdk
import platform
import os
import json
from datetime import datetime


class MonocularCalibration:
    def __init__(self, chessboard_size=(9, 6), square_size=25.0):
        """
        Args:
            chessboard_size: (cols, rows) número de cantos internos do tabuleiro
            square_size: tamanho do quadrado em mm
        """
        self.chessboard_size = chessboard_size
        self.square_size = square_size
        
        # Preparar pontos 3D do tabuleiro (0,0,0), (25,0,0), (50,0,0) ...
        self.objp = np.zeros((chessboard_size[0] * chessboard_size[1], 3), np.float32)
        self.objp[:, :2] = np.mgrid[0:chessboard_size[0], 0:chessboard_size[1]].T.reshape(-1, 2)
        self.objp *= square_size
        
        # Arrays para armazenar pontos 3D e 2D
        self.objpoints = []  # Pontos 3D no espaço real
        self.imgpoints = []  # Pontos 2D no plano da imagem
        
        self.camera_matrix = None
        self.dist_coeffs = None
        self.rvecs = None
        self.tvecs = None
        self.image_size = None
        
        self.hCamera = 0
        self.pFrameBuffer = 0
        self.cap = None
        
    def initialize_camera(self):
        """Inicializa a câmera usando o SDK"""
        DevList = mvsdk.CameraEnumerateDevice()
        nDev = len(DevList)
        
        if nDev < 1:
            print("❌ Nenhuma câmera encontrada!")
            return False
        
        print("\n📷 Câmeras disponíveis:")
        for i, DevInfo in enumerate(DevList):
            print(f"{i}: {DevInfo.GetFriendlyName()} - {DevInfo.GetPortType()}")
        
        i = 0 if nDev == 1 else int(input("\nSelecione a câmera: "))
        DevInfo = DevList[i]
        
        try:
            self.hCamera = mvsdk.CameraInit(DevInfo, -1, -1)
        except mvsdk.CameraException as e:
            print(f"❌ Falha ao inicializar câmera ({e.error_code}): {e.message}")
            return False
        
        # Obter capacidades da câmera
        self.cap = mvsdk.CameraGetCapability(self.hCamera)
        
        # Verificar se é monocromática ou colorida
        monoCamera = (self.cap.sIspCapacity.bMonoSensor != 0)
        
        if monoCamera:
            mvsdk.CameraSetIspOutFormat(self.hCamera, mvsdk.CAMERA_MEDIA_TYPE_MONO8)
        else:
            mvsdk.CameraSetIspOutFormat(self.hCamera, mvsdk.CAMERA_MEDIA_TYPE_BGR8)
        
        # Configurar modo de captura contínua
        mvsdk.CameraSetTriggerMode(self.hCamera, 0)
        
        # Exposição manual - 30ms
        mvsdk.CameraSetAeState(self.hCamera, 0)
        mvsdk.CameraSetExposureTime(self.hCamera, 30 * 1000)
        
        # Alocar buffer de frame
        FrameBufferSize = (self.cap.sResolutionRange.iWidthMax * 
                          self.cap.sResolutionRange.iHeightMax * 
                          (1 if monoCamera else 3))
        self.pFrameBuffer = mvsdk.CameraAlignMalloc(FrameBufferSize, 16)
        
        # Iniciar captura
        mvsdk.CameraPlay(self.hCamera)
        
        print(f"✅ Câmera inicializada: {DevInfo.GetFriendlyName()}")
        return True
    
    def grab_frame(self):
        """Captura um frame da câmera"""
        try:
            pRawData, FrameHead = mvsdk.CameraGetImageBuffer(self.hCamera, 200)
            mvsdk.CameraImageProcess(self.hCamera, pRawData, self.pFrameBuffer, FrameHead)
            mvsdk.CameraReleaseImageBuffer(self.hCamera, pRawData)
            
            # Inverter frame no Windows
            if platform.system() == "Windows":
                mvsdk.CameraFlipFrameBuffer(self.pFrameBuffer, FrameHead, 1)
            
            # Converter para formato OpenCV
            frame_data = (mvsdk.c_ubyte * FrameHead.uBytes).from_address(self.pFrameBuffer)
            frame = np.frombuffer(frame_data, dtype=np.uint8)
            
            channels = 1 if FrameHead.uiMediaType == mvsdk.CAMERA_MEDIA_TYPE_MONO8 else 3
            frame = frame.reshape((FrameHead.iHeight, FrameHead.iWidth, channels))
            
            return frame
        except mvsdk.CameraException as e:
            if e.error_code != mvsdk.CAMERA_STATUS_TIME_OUT:
                print(f"❌ Erro ao capturar frame ({e.error_code}): {e.message}")
            return None
    
    def capture_calibration_images(self, num_images=20, save_dir='calibration_images'):
        """Captura imagens do tabuleiro de xadrez para calibração"""
        os.makedirs(save_dir, exist_ok=True)
        
        print("\n" + "="*60)
        print("🎯 CAPTURA DE IMAGENS PARA CALIBRAÇÃO")
        print("="*60)
        print(f"Tabuleiro: {self.chessboard_size[0]}x{self.chessboard_size[1]} cantos internos")
        print(f"Tamanho do quadrado: {self.square_size}mm")
        print(f"Meta: {num_images} imagens")
        print("\nControles:")
        print("  ESPAÇO - Capturar imagem (quando tabuleiro detectado)")
        print("  'r'    - Reiniciar captura")
        print("  'q'    - Sair")
        print("="*60 + "\n")
        
        captured_count = 0
        
        while captured_count < num_images:
            frame = self.grab_frame()
            if frame is None:
                continue
            
            # Converter para escala de cinza
            if len(frame.shape) == 3:
                gray = cv2.cvtColor(frame, cv2.COLOR_BGR2GRAY)
            else:
                gray = frame
            
            # Detectar cantos do tabuleiro
            ret, corners = cv2.findChessboardCorners(
                gray, 
                self.chessboard_size,
                cv2.CALIB_CB_ADAPTIVE_THRESH + cv2.CALIB_CB_NORMALIZE_IMAGE
            )
            
            # Desenhar cantos se detectados
            display_frame = frame.copy() if len(frame.shape) == 3 else cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
            
            if ret:
                # Refinar posição dos cantos
                corners_refined = cv2.cornerSubPix(
                    gray, corners, (11, 11), (-1, -1),
                    criteria=(cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.001)
                )
                
                cv2.drawChessboardCorners(display_frame, self.chessboard_size, corners_refined, ret)
                
                # Adicionar texto de instrução
                cv2.putText(display_frame, "TABULEIRO DETECTADO - Pressione ESPACO", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
            else:
                cv2.putText(display_frame, "Posicione o tabuleiro de xadrez", 
                           (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 0, 255), 2)
            
            # Contador
            cv2.putText(display_frame, f"Capturadas: {captured_count}/{num_images}", 
                       (10, display_frame.shape[0] - 10), cv2.FONT_HERSHEY_SIMPLEX, 
                       0.7, (255, 255, 255), 2)
            
            cv2.imshow("Calibracao Monocular", display_frame)
            
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord(' ') and ret:
                # Capturar imagem
                self.objpoints.append(self.objp)
                self.imgpoints.append(corners_refined)
                
                # Salvar imagem
                img_name = f"calib_{captured_count:02d}.png"
                cv2.imwrite(os.path.join(save_dir, img_name), frame)
                
                captured_count += 1
                print(f"✅ Imagem {captured_count}/{num_images} capturada")
                
            elif key == ord('r'):
                # Reiniciar
                self.objpoints.clear()
                self.imgpoints.clear()
                captured_count = 0
                print("🔄 Captura reiniciada")
                
            elif key == ord('q'):
                print("❌ Captura cancelada")
                cv2.destroyAllWindows()
                return False
        
        cv2.destroyAllWindows()
        
        if len(frame.shape) == 3:
            self.image_size = (gray.shape[1], gray.shape[0])
        else:
            self.image_size = (frame.shape[1], frame.shape[0])
        
        print(f"\n✅ {captured_count} imagens capturadas com sucesso!")
        return True
    
    def calibrate(self):
        """Realiza a calibração da câmera"""
        if len(self.objpoints) == 0:
            print("❌ Nenhuma imagem capturada para calibração")
            return False
        
        print("\n" + "="*60)
        print("🔬 CALCULANDO CALIBRAÇÃO...")
        print("="*60)
        
        ret, self.camera_matrix, self.dist_coeffs, self.rvecs, self.tvecs = cv2.calibrateCamera(
            self.objpoints, 
            self.imgpoints, 
            self.image_size, 
            None, 
            None
        )
        
        if not ret:
            print("❌ Falha na calibração")
            return False
        
        # Calcular erro de reprojeção
        total_error = 0
        for i in range(len(self.objpoints)):
            imgpoints2, _ = cv2.projectPoints(
                self.objpoints[i], self.rvecs[i], self.tvecs[i], 
                self.camera_matrix, self.dist_coeffs
            )
            error = cv2.norm(self.imgpoints[i], imgpoints2, cv2.NORM_L2) / len(imgpoints2)
            total_error += error
        
        mean_error = total_error / len(self.objpoints)
        
        print(f"\n✅ Calibração concluída!")
        print(f"📊 Erro médio de reprojeção: {mean_error:.4f} pixels")
        print("\n📐 Matriz da câmera (K):")
        print(self.camera_matrix)
        print("\n📏 Coeficientes de distorção:")
        print(self.dist_coeffs)
        
        return True
    
    def save_calibration(self, filename='camera_calibration.json'):
        """Salva os parâmetros de calibração em arquivo JSON"""
        if self.camera_matrix is None:
            print("❌ Nenhuma calibração para salvar")
            return False
        
        calib_data = {
            'calibration_date': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'chessboard_size': self.chessboard_size,
            'square_size': self.square_size,
            'image_size': self.image_size,
            'camera_matrix': self.camera_matrix.tolist(),
            'distortion_coefficients': self.dist_coeffs.tolist(),
            'num_images': len(self.objpoints),
            'reprojection_error': float(self._calculate_reprojection_error())
        }
        
        with open(filename, 'w') as f:
            json.dump(calib_data, f, indent=4)
        
        print(f"\n💾 Calibração salva em: {filename}")
        return True
    
    def _calculate_reprojection_error(self):
        """Calcula erro médio de reprojeção"""
        total_error = 0
        for i in range(len(self.objpoints)):
            imgpoints2, _ = cv2.projectPoints(
                self.objpoints[i], self.rvecs[i], self.tvecs[i], 
                self.camera_matrix, self.dist_coeffs
            )
            error = cv2.norm(self.imgpoints[i], imgpoints2, cv2.NORM_L2) / len(imgpoints2)
            total_error += error
        return total_error / len(self.objpoints)
    
    def test_undistortion(self):
        """Testa a correção de distorção em tempo real"""
        print("\n" + "="*60)
        print("🔍 TESTE DE CORREÇÃO DE DISTORÇÃO")
        print("="*60)
        print("Controles:")
        print("  'q' - Sair")
        print("="*60 + "\n")
        
        while True:
            frame = self.grab_frame()
            if frame is None:
                continue
            
            # Aplicar correção de distorção
            h, w = frame.shape[:2]
            newcameramtx, roi = cv2.getOptimalNewCameraMatrix(
                self.camera_matrix, self.dist_coeffs, (w, h), 1, (w, h)
            )
            
            undistorted = cv2.undistort(frame, self.camera_matrix, self.dist_coeffs, None, newcameramtx)
            
            # Crop a imagem baseado no ROI
            x, y, w, h = roi
            undistorted = undistorted[y:y+h, x:x+w]
            
            # Redimensionar para comparação lado a lado
            frame_resized = cv2.resize(frame, (640, 480))
            undistorted_resized = cv2.resize(undistorted, (640, 480))
            
            # Criar visualização lado a lado
            comparison = np.hstack([frame_resized, undistorted_resized])
            
            cv2.putText(comparison, "Original", (10, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            cv2.putText(comparison, "Corrigida", (660, 30), 
                       cv2.FONT_HERSHEY_SIMPLEX, 1, (0, 255, 0), 2)
            
            cv2.imshow("Teste de Correcao de Distorcao", comparison)
            
            if cv2.waitKey(1) & 0xFF == ord('q'):
                break
        
        cv2.destroyAllWindows()
    
    def cleanup(self):
        """Libera recursos da câmera"""
        if self.hCamera > 0:
            mvsdk.CameraUnInit(self.hCamera)
            self.hCamera = 0
        
        if self.pFrameBuffer > 0:
            mvsdk.CameraAlignFree(self.pFrameBuffer)
            self.pFrameBuffer = 0


def main():
    print("="*60)
    print("🎯 CALIBRAÇÃO MONOCULAR DE CÂMERA")
    print("="*60)
    
    # Parâmetros do tabuleiro
    print("\n⚙️ Configuração do tabuleiro de xadrez:")
    cols = int(input("Número de cantos internos (colunas) [padrão: 9]: ") or "9")
    rows = int(input("Número de cantos internos (linhas) [padrão: 6]: ") or "6")
    square_size = float(input("Tamanho do quadrado em mm [padrão: 25.0]: ") or "25.0")
    num_images = int(input("Número de imagens para captura [padrão: 20]: ") or "20")
    
    calib = MonocularCalibration(
        chessboard_size=(cols, rows),
        square_size=square_size
    )
    
    try:
        # Inicializar câmera
        if not calib.initialize_camera():
            return
        
        # Capturar imagens
        if not calib.capture_calibration_images(num_images=num_images):
            return
        
        # Realizar calibração
        if not calib.calibrate():
            return
        
        # Salvar calibração
        calib.save_calibration('camera_calibration_mono.json')
        
        # Testar correção de distorção
        test = input("\n🔍 Deseja testar a correção de distorção? (s/n): ")
        if test.lower() == 's':
            calib.test_undistortion()
        
        print("\n✅ Processo de calibração concluído com sucesso!")
        
    except KeyboardInterrupt:
        print("\n\n⚠️ Processo interrompido pelo usuário")
    finally:
        calib.cleanup()
        cv2.destroyAllWindows()


if __name__ == '__main__':
    main()
