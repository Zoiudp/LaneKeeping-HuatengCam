"""
Gerenciamento de parâmetros e histórico temporal
"""

import numpy as np
import time
from collections import deque
from dataclasses import dataclass
from typing import Optional, Tuple


@dataclass
class LaneDetection:
    """Estrutura para armazenar uma detecção de faixa individual"""
    coefficients: np.ndarray  # Coeficientes do polinômio [a, b, c] para ax² + bx + c
    x_base: float            # Posição X na base da imagem
    x_top: float             # Posição X no topo da imagem
    curvature: float         # Raio de curvatura em pixels
    confidence: float        # Confiança da detecção (0-1)
    timestamp: float         # Timestamp da detecção


class TemporalLaneHistory:
    """
    Gerenciador de histórico temporal para detecções de faixas.
    Implementa suavização usando média móvel ponderada.
    """
    
    def __init__(self, max_history: int = 10):
        """
        Args:
            max_history: Número máximo de frames a armazenar no histórico
        """
        self.max_history = max_history
        self.left_history = deque(maxlen=max_history)
        self.right_history = deque(maxlen=max_history)
        self.offset_history = deque(maxlen=max_history)
        self.curvature_history = deque(maxlen=max_history)
        
    def add_detection(self, left_lane: Optional[LaneDetection], 
                     right_lane: Optional[LaneDetection],
                     offset: float, curvature: float):
        """Adiciona nova detecção ao histórico"""
        if left_lane is not None:
            self.left_history.append(left_lane)
        if right_lane is not None:
            self.right_history.append(right_lane)
        self.offset_history.append(offset)
        self.curvature_history.append(curvature)
    
    def get_smoothed_lanes(self) -> Tuple[Optional[np.ndarray], Optional[np.ndarray]]:
        """
        Retorna coeficientes suavizados das faixas usando média ponderada.
        Detecções mais recentes têm maior peso.
        """
        left_coeffs = None
        right_coeffs = None
        
        if len(self.left_history) > 0:
            # Pesos exponencialmente decrescentes
            weights = np.exp(np.linspace(-2, 0, len(self.left_history)))
            weights /= weights.sum()
            
            coeffs_array = np.array([lane.coefficients for lane in self.left_history])
            left_coeffs = np.average(coeffs_array, axis=0, weights=weights)
        
        if len(self.right_history) > 0:
            weights = np.exp(np.linspace(-2, 0, len(self.right_history)))
            weights /= weights.sum()
            
            coeffs_array = np.array([lane.coefficients for lane in self.right_history])
            right_coeffs = np.average(coeffs_array, axis=0, weights=weights)
        
        return left_coeffs, right_coeffs
    
    def get_smoothed_offset(self) -> float:
        """Retorna offset lateral suavizado"""
        if len(self.offset_history) == 0:
            return 0.0
        
        weights = np.exp(np.linspace(-1, 0, len(self.offset_history)))
        weights /= weights.sum()
        return np.average(list(self.offset_history), weights=weights)
    
    def get_smoothed_curvature(self) -> float:
        """Retorna curvatura suavizada"""
        if len(self.curvature_history) == 0:
            return 0.0
        
        weights = np.exp(np.linspace(-1, 0, len(self.curvature_history)))
        weights /= weights.sum()
        return np.average(list(self.curvature_history), weights=weights)
    
    def reset(self):
        """Limpa todo o histórico"""
        self.left_history.clear()
        self.right_history.clear()
        self.offset_history.clear()
        self.curvature_history.clear()


class PipelineParameters:
    """Classe para gerenciar todos os parâmetros da pipeline"""
    
    def __init__(self):
        # Parâmetros ROI (Region of Interest) para Bird's Eye View
        self.roi_top_left_x = 200
        self.roi_top_left_y = 300
        self.roi_top_right_x = 440
        self.roi_top_right_y = 300
        self.roi_bottom_left_x = 50
        self.roi_bottom_left_y = 450
        self.roi_bottom_right_x = 590
        self.roi_bottom_right_y = 450
        
        # Dimensões do plano BEV
        self.bev_width = 400
        self.bev_height = 600
        
        # Parâmetros CLAHE
        self.clahe_clip_limit = 20  # 2.0 * 10
        self.clahe_grid_size = 8
        
        # Parâmetros HSV para segmentação de faixas amarelas
        self.h_min = 15
        self.h_max = 35
        self.s_min = 80
        self.s_max = 255
        self.v_min = 150
        self.v_max = 255
        
        # Parâmetros morfológicos
        self.morph_kernel_size = 5
        self.morph_iterations = 1
        
        # Parâmetros Hough Transform
        self.hough_threshold = 30
        self.hough_min_line_length = 40
        self.hough_max_line_gap = 100
        
        # Histórico temporal
        self.temporal_window = 10
        
        # Resolução do vídeo (será atualizada dinamicamente)
        self.video_width = 1920
        self.video_height = 1080
    
    def initialize_roi_for_resolution(self, width: int, height: int):
        """
        Inicializa a ROI com valores proporcionais à resolução do vídeo.
        
        Args:
            width: Largura do frame
            height: Altura do frame
        """
        self.roi_top_left_x = int(width * 0.35)
        self.roi_top_left_y = int(height * 0.6)
        self.roi_top_right_x = int(width * 0.65)
        self.roi_top_right_y = int(height * 0.6)
        self.roi_bottom_left_x = int(width * 0.1)
        self.roi_bottom_left_y = int(height * 0.95)
        self.roi_bottom_right_x = int(width * 0.9)
        self.roi_bottom_right_y = int(height * 0.95)
        
        self.video_width = width
        self.video_height = height
