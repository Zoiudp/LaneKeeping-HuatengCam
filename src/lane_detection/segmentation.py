"""
Segmentação de faixas usando HSV e operações morfológicas
"""

import cv2
import numpy as np
from .parameters import PipelineParameters


def segment_yellow_lanes(img: np.ndarray, params: PipelineParameters) -> np.ndarray:
    """
    Segmenta faixas amarelas usando threshold HSV.
    
    Espaço HSV (Hue, Saturation, Value):
    - H (Matiz): Tipo de cor (0-179 no OpenCV)
    - S (Saturação): Intensidade da cor (0-255)
    - V (Valor/Brilho): Claridade (0-255)
    
    Faixas amarelas típicas:
    - H: 15-35 (amarelo)
    - S: 80-255 (cores saturadas)
    - V: 150-255 (brilhante)
    
    Args:
        img: Imagem de entrada (BGR)
        params: Parâmetros da pipeline
    
    Returns:
        Máscara binária (0 ou 255)
    """
    
    # Converte BGR para HSV
    hsv = cv2.cvtColor(img, cv2.COLOR_BGR2HSV)
    
    # Define limites inferior e superior
    lower_yellow = np.array([params.h_min, params.s_min, params.v_min])
    upper_yellow = np.array([params.h_max, params.s_max, params.v_max])
    
    # Aplica threshold
    mask = cv2.inRange(hsv, lower_yellow, upper_yellow)
    
    return mask


def segment_white_lanes(img: np.ndarray) -> np.ndarray:
    """
    Segmenta faixas brancas (fallback para quando amarelas não são detectadas).
    
    Args:
        img: Imagem de entrada (BGR)
    
    Returns:
        Máscara binária (0 ou 255)
    """
    
    # Converte para escala de cinza
    gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
    
    # Threshold adaptativo para branco
    _, mask = cv2.threshold(gray, 200, 255, cv2.THRESH_BINARY)
    
    return mask


def morphological_operations(mask: np.ndarray, params: PipelineParameters) -> np.ndarray:
    """
    Aplica operações morfológicas para limpar a máscara binária.
    
    Sequência:
    1. Erosão - Remove pequenos ruídos
    2. Dilatação - Reconecta regiões fragmentadas
    3. Closing - Preenche pequenos buracos
    
    Args:
        mask: Máscara binária
        params: Parâmetros da pipeline
    
    Returns:
        Máscara limpa
    """
    
    # Garante que kernel size é ímpar
    kernel_size = params.morph_kernel_size
    if kernel_size % 2 == 0:
        kernel_size += 1
    
    # Cria kernel elíptico (mais suave que retangular)
    kernel = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (kernel_size, kernel_size))
    
    # Erosão seguida de dilatação (Opening) - Remove ruído
    mask_clean = cv2.morphologyEx(mask, cv2.MORPH_OPEN, kernel, iterations=params.morph_iterations)
    
    # Dilatação seguida de erosão (Closing) - Preenche gaps
    mask_clean = cv2.morphologyEx(mask_clean, cv2.MORPH_CLOSE, kernel, iterations=params.morph_iterations)
    
    return mask_clean
