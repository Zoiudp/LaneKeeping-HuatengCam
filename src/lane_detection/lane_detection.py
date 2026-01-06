"""
Detecção de faixas usando Hough Transform e ajuste polinomial
"""

import cv2
import numpy as np
import time
from typing import List, Tuple, Optional
from .parameters import PipelineParameters, LaneDetection


def detect_lane_lines(mask: np.ndarray, params: PipelineParameters) -> Tuple[Optional[LaneDetection], Optional[LaneDetection]]:
    """
    Detecta faixas esquerda e direita usando Hough Transform e ajuste polinomial.
    
    Args:
        mask: Máscara binária com faixas
        params: Parâmetros da pipeline
    
    Returns:
        Tuple com (faixa_esquerda, faixa_direita) ou None se não detectadas
    """
    
    # Aplica Hough Line Transform Probabilística
    lines = cv2.HoughLinesP(
        mask,
        rho=1,
        theta=np.pi/180,
        threshold=params.hough_threshold,
        minLineLength=params.hough_min_line_length,
        maxLineGap=params.hough_max_line_gap
    )
    
    if lines is None or len(lines) == 0:
        return None, None
    
    # Separa linhas em esquerda e direita baseado no centro da imagem
    img_center_x = mask.shape[1] // 2
    left_lines = []
    right_lines = []
    
    for line in lines:
        x1, y1, x2, y2 = line[0]
        
        # Calcula inclinação
        if x2 - x1 == 0:
            continue
        slope = (y2 - y1) / (x2 - x1)
        
        # Filtra linhas horizontais
        if abs(slope) < 0.3:
            continue
        
        # Centro da linha
        center_x = (x1 + x2) / 2
        
        # Classifica como esquerda ou direita
        if center_x < img_center_x and slope < 0:  # Linha esquerda (inclinação negativa)
            left_lines.append((x1, y1, x2, y2, slope))
        elif center_x > img_center_x and slope > 0:  # Linha direita (inclinação positiva)
            right_lines.append((x1, y1, x2, y2, slope))
    
    # Ajusta polinômios para cada lado
    left_lane = fit_polynomial_lane(left_lines, mask.shape) if left_lines else None
    right_lane = fit_polynomial_lane(right_lines, mask.shape) if right_lines else None
    
    return left_lane, right_lane


def fit_polynomial_lane(lines: List, img_shape: Tuple) -> Optional[LaneDetection]:
    """
    Ajusta um polinômio de 2º grau para um conjunto de linhas.
    
    Args:
        lines: Lista de linhas (x1, y1, x2, y2, slope)
        img_shape: Dimensões da imagem (height, width)
    
    Returns:
        LaneDetection ou None se ajuste falhar
    """
    
    if not lines:
        return None
    
    # Extrai pontos de todas as linhas
    points_x = []
    points_y = []
    
    for x1, y1, x2, y2, _ in lines:
        points_x.extend([x1, x2])
        points_y.extend([y1, y2])
    
    if len(points_x) < 3:
        return None
    
    points_x = np.array(points_x)
    points_y = np.array(points_y)
    
    try:
        # Ajusta polinômio de 2º grau: x = ay² + by + c
        # (invertido porque y cresce de cima para baixo)
        coeffs = np.polyfit(points_y, points_x, 2)
        
        # Calcula posições na base e no topo
        height = img_shape[0]
        x_base = np.polyval(coeffs, height - 1)
        x_top = np.polyval(coeffs, 0)
        
        # Calcula curvatura aproximada
        curvature = calculate_curvature(coeffs, height)
        
        # Confiança baseada no número de pontos
        confidence = min(1.0, len(points_x) / 50.0)
        
        return LaneDetection(
            coefficients=coeffs,
            x_base=float(x_base),
            x_top=float(x_top),
            curvature=curvature,
            confidence=confidence,
            timestamp=time.time()
        )
    
    except np.linalg.LinAlgError:
        return None


def calculate_curvature(coeffs: np.ndarray, y_eval: int) -> float:
    """
    Calcula o raio de curvatura aproximado.
    
    Para polinômio x = ay² + by + c:
    R = ((1 + (dx/dy)²)^(3/2)) / |d²x/dy²|
    
    Args:
        coeffs: Coeficientes [a, b, c]
        y_eval: Ponto Y onde avaliar a curvatura
    
    Returns:
        Raio de curvatura em pixels
    """
    
    a, b, c = coeffs
    
    # Primeira derivada: dx/dy = 2ay + b
    dx_dy = 2 * a * y_eval + b
    
    # Segunda derivada: d²x/dy² = 2a
    d2x_dy2 = 2 * a
    
    if abs(d2x_dy2) < 1e-6:
        return 999999.0  # Linha reta
    
    # Fórmula da curvatura
    curvature = ((1 + dx_dy**2)**1.5) / abs(d2x_dy2)
    
    return float(curvature)


def draw_lane_overlay(img: np.ndarray, left_lane: Optional[LaneDetection], 
                      right_lane: Optional[LaneDetection], color=(0, 255, 0), 
                      thickness=3) -> np.ndarray:
    """
    Desenha as faixas detectadas sobre a imagem.
    
    Args:
        img: Imagem de entrada
        left_lane: Detecção da faixa esquerda
        right_lane: Detecção da faixa direita
        color: Cor das linhas (BGR)
        thickness: Espessura das linhas
    
    Returns:
        Imagem com faixas desenhadas
    """
    
    overlay = img.copy()
    height = img.shape[0]
    
    # Desenha faixa esquerda
    if left_lane is not None:
        y_points = np.linspace(0, height - 1, height)
        x_points = np.polyval(left_lane.coefficients, y_points)
        
        points = np.array([np.column_stack((x_points, y_points))], dtype=np.int32)
        cv2.polylines(overlay, points, False, (255, 0, 0), thickness)  # Azul
    
    # Desenha faixa direita
    if right_lane is not None:
        y_points = np.linspace(0, height - 1, height)
        x_points = np.polyval(right_lane.coefficients, y_points)
        
        points = np.array([np.column_stack((x_points, y_points))], dtype=np.int32)
        cv2.polylines(overlay, points, False, (0, 0, 255), thickness)  # Vermelho
    
    # Preenche área entre as faixas
    if left_lane is not None and right_lane is not None:
        y_points = np.linspace(0, height - 1, height)
        left_x = np.polyval(left_lane.coefficients, y_points)
        right_x = np.polyval(right_lane.coefficients, y_points)
        
        # Cria polígono
        left_points = np.column_stack((left_x, y_points))
        right_points = np.column_stack((right_x, y_points))
        polygon_points = np.vstack((left_points, np.flipud(right_points))).astype(np.int32)
        
        # Desenha polígono semi-transparente
        overlay_poly = overlay.copy()
        cv2.fillPoly(overlay_poly, [polygon_points], (0, 255, 0))
        cv2.addWeighted(overlay_poly, 0.3, overlay, 0.7, 0, overlay)
    
    return overlay
