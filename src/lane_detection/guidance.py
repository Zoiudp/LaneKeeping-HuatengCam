"""
Lógica de guiagem veicular e processamento completo de frames
"""

import numpy as np
import time
from typing import Tuple, Optional
from .parameters import PipelineParameters, LaneDetection, TemporalLaneHistory
from .transformations import apply_birds_eye_view, draw_roi_overlay, apply_clahe
from .segmentation import segment_yellow_lanes, morphological_operations
from .lane_detection import detect_lane_lines, draw_lane_overlay


def calculate_vehicle_guidance(left_lane: Optional[LaneDetection], 
                               right_lane: Optional[LaneDetection],
                               img_width: int) -> Tuple[float, float, str]:
    """
    Calcula offset lateral e comando de direção.
    
    Args:
        left_lane: Detecção da faixa esquerda
        right_lane: Detecção da faixa direita
        img_width: Largura da imagem
    
    Returns:
        Tuple com (offset_pixels, curvature, comando)
        - offset_pixels: Deslocamento lateral em pixels (positivo = direita)
        - curvature: Raio de curvatura médio
        - comando: "ESQUERDA", "DIREITA" ou "RETO"
    """
    
    # Centro do veículo (base da imagem)
    vehicle_center = img_width / 2
    
    # Se ambas as faixas detectadas
    if left_lane is not None and right_lane is not None:
        # Centro da pista na base da imagem
        lane_center = (left_lane.x_base + right_lane.x_base) / 2
        
        # Offset em pixels (positivo = veículo está à direita do centro)
        offset = vehicle_center - lane_center
        
        # Curvatura média
        curvature = (left_lane.curvature + right_lane.curvature) / 2
    
    # Se apenas faixa esquerda detectada
    elif left_lane is not None:
        # Assume largura padrão de pista (metade da imagem)
        estimated_lane_center = left_lane.x_base + (img_width / 4)
        offset = vehicle_center - estimated_lane_center
        curvature = left_lane.curvature
    
    # Se apenas faixa direita detectada
    elif right_lane is not None:
        # Assume largura padrão de pista
        estimated_lane_center = right_lane.x_base - (img_width / 4)
        offset = vehicle_center - estimated_lane_center
        curvature = right_lane.curvature
    
    # Nenhuma faixa detectada
    else:
        return 0.0, 0.0, "SEM DETECÇÃO"
    
    # Gera comando baseado no offset
    # Threshold: 20 pixels (ajustável)
    offset_threshold = 20
    
    if offset > offset_threshold:
        comando = "⬅️ ESQUERDA"
    elif offset < -offset_threshold:
        comando = "➡️ DIREITA"
    else:
        comando = "⬆️ RETO"
    
    return float(offset), float(curvature), comando


def process_frame_with_temporal_smoothing(frame: np.ndarray, params: PipelineParameters, 
                                         lane_history: TemporalLaneHistory) -> dict:
    """
    Processa um frame completo com suavização temporal.
    
    Args:
        frame: Frame de entrada
        params: Parâmetros da pipeline
        lane_history: Histórico temporal
    
    Returns:
        Dicionário com resultados intermediários e finais
    """
    
    results = {}
    
    # 1. Desenha ROI na imagem original
    results['frame_with_roi'] = draw_roi_overlay(frame, params)
    
    # 2. Aplica Bird's Eye View
    bev_img, M, M_inv = apply_birds_eye_view(frame, params)
    results['bev'] = bev_img
    results['transform_matrix'] = M
    results['inv_transform_matrix'] = M_inv
    
    # 3. Aplica CLAHE
    bev_clahe = apply_clahe(bev_img, params)
    results['bev_clahe'] = bev_clahe
    
    # 4. Segmenta faixas amarelas
    yellow_mask = segment_yellow_lanes(bev_clahe, params)
    results['yellow_mask'] = yellow_mask
    
    # 5. Pós-processamento morfológico
    clean_mask = morphological_operations(yellow_mask, params)
    results['clean_mask'] = clean_mask
    
    # 6. Detecta faixas
    left_lane, right_lane = detect_lane_lines(clean_mask, params)
    
    # 7. Calcula guiagem (SEM suavização ainda)
    offset_raw, curvature_raw, comando = calculate_vehicle_guidance(
        left_lane, right_lane, bev_img.shape[1]
    )
    
    # 8. Adiciona ao histórico temporal
    lane_history.add_detection(left_lane, right_lane, offset_raw, curvature_raw)
    
    # 9. Obtém valores suavizados
    left_coeffs_smooth, right_coeffs_smooth = lane_history.get_smoothed_lanes()
    offset_smooth = lane_history.get_smoothed_offset()
    curvature_smooth = lane_history.get_smoothed_curvature()
    
    # 10. Cria LaneDetections suavizadas para visualização
    left_lane_smooth = None
    right_lane_smooth = None
    
    if left_coeffs_smooth is not None:
        left_lane_smooth = LaneDetection(
            coefficients=left_coeffs_smooth,
            x_base=float(np.polyval(left_coeffs_smooth, bev_img.shape[0] - 1)),
            x_top=float(np.polyval(left_coeffs_smooth, 0)),
            curvature=curvature_smooth,
            confidence=1.0,
            timestamp=time.time()
        )
    
    if right_coeffs_smooth is not None:
        right_lane_smooth = LaneDetection(
            coefficients=right_coeffs_smooth,
            x_base=float(np.polyval(right_coeffs_smooth, bev_img.shape[0] - 1)),
            x_top=float(np.polyval(right_coeffs_smooth, 0)),
            curvature=curvature_smooth,
            confidence=1.0,
            timestamp=time.time()
        )
    
    # 11. Gera comando com offset suavizado
    if abs(offset_smooth) > 20:
        comando_smooth = "⬅️ ESQUERDA" if offset_smooth > 0 else "➡️ DIREITA"
    else:
        comando_smooth = "⬆️ RETO"
    
    # 12. Desenha faixas suavizadas
    bev_with_lanes = draw_lane_overlay(bev_img, left_lane_smooth, right_lane_smooth)
    results['bev_with_lanes'] = bev_with_lanes
    
    # Armazena resultados
    results['left_lane'] = left_lane
    results['right_lane'] = right_lane
    results['left_lane_smooth'] = left_lane_smooth
    results['right_lane_smooth'] = right_lane_smooth
    results['offset_raw'] = offset_raw
    results['offset_smooth'] = offset_smooth
    results['curvature_raw'] = curvature_raw
    results['curvature_smooth'] = curvature_smooth
    results['comando'] = comando_smooth
    
    return results
