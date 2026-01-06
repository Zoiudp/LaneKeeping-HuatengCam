"""
Transformações de imagem: Bird's Eye View e CLAHE
"""

import cv2
import numpy as np
from typing import Tuple
from .parameters import PipelineParameters


def apply_birds_eye_view(img: np.ndarray, params: PipelineParameters) -> Tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Aplica transformação Bird's Eye View usando homografia.
    
    Args:
        img: Imagem de entrada
        params: Parâmetros da pipeline (inclui coordenadas ROI)
    
    Returns:
        Tuple contendo:
        - Imagem transformada (BEV)
        - Matriz de transformação
        - Matriz de transformação inversa
    """
    
    # Pontos de origem (ROI na imagem original)
    src_points = np.float32([
        [params.roi_top_left_x, params.roi_top_left_y],        # Top-left
        [params.roi_top_right_x, params.roi_top_right_y],      # Top-right
        [params.roi_bottom_right_x, params.roi_bottom_right_y],# Bottom-right
        [params.roi_bottom_left_x, params.roi_bottom_left_y]   # Bottom-left
    ])
    
    # Pontos de destino (retângulo no plano BEV)
    dst_points = np.float32([
        [0, 0],                              # Top-left
        [params.bev_width, 0],               # Top-right
        [params.bev_width, params.bev_height],# Bottom-right
        [0, params.bev_height]               # Bottom-left
    ])
    
    # Calcula matriz de transformação
    M = cv2.getPerspectiveTransform(src_points, dst_points)
    M_inv = cv2.getPerspectiveTransform(dst_points, src_points)
    
    # Aplica transformação
    bev_img = cv2.warpPerspective(img, M, (params.bev_width, params.bev_height))
    
    return bev_img, M, M_inv


def draw_roi_overlay(img: np.ndarray, params: PipelineParameters, 
                     color=(0, 255, 0), thickness=2) -> np.ndarray:
    """
    Desenha a ROI sobre a imagem original para visualização.
    
    Args:
        img: Imagem original
        params: Parâmetros da pipeline
        color: Cor das linhas (BGR)
        thickness: Espessura das linhas
    
    Returns:
        Imagem com ROI desenhada
    """
    
    overlay = img.copy()
    
    # Define os pontos da ROI
    roi_points = np.array([
        [params.roi_top_left_x, params.roi_top_left_y],
        [params.roi_top_right_x, params.roi_top_right_y],
        [params.roi_bottom_right_x, params.roi_bottom_right_y],
        [params.roi_bottom_left_x, params.roi_bottom_left_y]
    ], dtype=np.int32)
    
    # Desenha polígono
    cv2.polylines(overlay, [roi_points], True, color, thickness)
    
    # Desenha círculos nos vértices
    for point in roi_points:
        cv2.circle(overlay, tuple(point), 5, color, -1)
    
    # Adiciona labels
    cv2.putText(overlay, "TL", tuple(roi_points[0]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    cv2.putText(overlay, "TR", tuple(roi_points[1]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    cv2.putText(overlay, "BR", tuple(roi_points[2]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    cv2.putText(overlay, "BL", tuple(roi_points[3]), cv2.FONT_HERSHEY_SIMPLEX, 0.5, color, 1)
    
    return overlay


def apply_clahe(img: np.ndarray, params: PipelineParameters) -> np.ndarray:
    """
    Aplica CLAHE (Contrast Limited Adaptive Histogram Equalization).
    
    CLAHE melhora o contraste local adaptando a equalização de histograma
    em pequenas regiões (tiles) da imagem, evitando amplificação excessiva de ruído.
    
    Args:
        img: Imagem de entrada (BGR)
        params: Parâmetros da pipeline
    
    Returns:
        Imagem com CLAHE aplicado (BGR)
    """
    
    # Converte BGR para LAB
    lab = cv2.cvtColor(img, cv2.COLOR_BGR2LAB)
    
    # Separa canais
    l, a, b = cv2.split(lab)
    
    # Cria objeto CLAHE
    clip_limit = params.clahe_clip_limit / 10.0  # Desnormaliza
    tile_grid_size = (params.clahe_grid_size, params.clahe_grid_size)
    
    clahe = cv2.createCLAHE(clipLimit=clip_limit, tileGridSize=tile_grid_size)
    
    # Aplica CLAHE apenas no canal L (luminosidade)
    l_clahe = clahe.apply(l)
    
    # Reconstrói imagem LAB
    lab_clahe = cv2.merge([l_clahe, a, b])
    
    # Converte de volta para BGR
    img_clahe = cv2.cvtColor(lab_clahe, cv2.COLOR_LAB2BGR)
    
    return img_clahe
