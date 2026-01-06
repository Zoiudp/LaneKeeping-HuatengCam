"""
Módulo para captura de vídeo e webcam
"""

import cv2


class VideoCapture:
    """Classe para captura unificada de vídeo ou webcam"""
    
    def __init__(self, source=0):
        """
        Args:
            source: 0 para webcam, ou caminho para arquivo de vídeo
        """
        self.source = source
        self.cap = None
        self.fps = 30
        self.frame_width = 640
        self.frame_height = 480
        
    def open(self):
        """Abre a fonte de vídeo"""
        self.cap = cv2.VideoCapture(self.source)
        
        if not self.cap.isOpened():
            raise ValueError(f"❌ Não foi possível abrir a fonte: {self.source}")
        
        # Obtém propriedades do vídeo
        self.fps = int(self.cap.get(cv2.CAP_PROP_FPS)) or 30
        self.frame_width = int(self.cap.get(cv2.CAP_PROP_FRAME_WIDTH))
        self.frame_height = int(self.cap.get(cv2.CAP_PROP_FRAME_HEIGHT))
        
        print(f"✅ Vídeo aberto com sucesso!")
        print(f"   📏 Resolução: {self.frame_width}x{self.frame_height}")
        print(f"   🎬 FPS: {self.fps}")
        
    def read(self):
        """Lê o próximo frame"""
        if self.cap is None:
            return False, None
        return self.cap.read()
    
    def release(self):
        """Libera os recursos"""
        if self.cap is not None:
            self.cap.release()
            print("🔒 Recursos de vídeo liberados")
    
    def __enter__(self):
        self.open()
        return self
    
    def __exit__(self, exc_type, exc_val, exc_tb):
        self.release()
