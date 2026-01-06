"""
Sistema de visualização com dashboard
"""

import cv2
import numpy as np


def create_dashboard(results: dict, frame_original: np.ndarray, lane_history=None) -> np.ndarray:
    """
    Cria um dashboard visual com todos os estágios da pipeline.
    
    Layout:
    [Frame Original + ROI] [BEV Original] [BEV + CLAHE]
    [Máscara Amarela]      [Máscara Limpa] [BEV + Faixas]
    [Informações Textuais - 2 colunas]
    
    Args:
        results: Dicionário com resultados da pipeline
        frame_original: Frame original
        lane_history: Histórico temporal (opcional)
    
    Returns:
        Imagem do dashboard
    """
    
    # Tamanho padrão para visualizações
    viz_height = 200
    viz_width = 300
    
    def resize_for_dashboard(img, height=viz_height, width=viz_width):
        """Redimensiona imagem para dashboard"""
        return cv2.resize(img, (width, height))
    
    # Prepara imagens
    img1 = resize_for_dashboard(results['frame_with_roi'])
    img2 = resize_for_dashboard(results['bev'])
    img3 = resize_for_dashboard(results['bev_clahe'])
    
    # Converte máscaras para BGR
    img4 = cv2.cvtColor(resize_for_dashboard(results['yellow_mask']), cv2.COLOR_GRAY2BGR)
    img5 = cv2.cvtColor(resize_for_dashboard(results['clean_mask']), cv2.COLOR_GRAY2BGR)
    img6 = resize_for_dashboard(results['bev_with_lanes'])
    
    # Primeira linha
    row1 = np.hstack([img1, img2, img3])
    
    # Segunda linha
    row2 = np.hstack([img4, img5, img6])
    
    # Painel de informações
    info_height = 150
    info_width = row1.shape[1]
    info_panel = np.zeros((info_height, info_width, 3), dtype=np.uint8)
    
    # Adiciona texto com informações
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.6
    thickness = 2
    color = (255, 255, 255)
    
    y_offset = 30
    line_height = 30
    
    # Coluna 1
    texts_col1 = [
        f"Comando: {results['comando']}",
        f"Offset (raw): {results['offset_raw']:.1f} px",
        f"Offset (smooth): {results['offset_smooth']:.1f} px",
        f"Curvatura (smooth): {results['curvature_smooth']:.0f} px"
    ]
    
    for i, text in enumerate(texts_col1):
        cv2.putText(info_panel, text, (20, y_offset + i * line_height), 
                   font, font_scale, color, thickness)
    
    # Coluna 2
    history_size = len(lane_history.left_history) if lane_history else 0
    max_history = lane_history.max_history if lane_history else 10
    
    texts_col2 = [
        f"Faixa Esq: {'✓' if results['left_lane'] is not None else '✗'}",
        f"Faixa Dir: {'✓' if results['right_lane'] is not None else '✗'}",
        f"Histórico: {history_size}/{max_history} frames",
        f"FPS: Calculado em tempo real"
    ]
    
    for i, text in enumerate(texts_col2):
        cv2.putText(info_panel, text, (info_width // 2 + 20, y_offset + i * line_height), 
                   font, font_scale, color, thickness)
    
    # Combina tudo
    dashboard = np.vstack([row1, row2, info_panel])
    
    # Adiciona labels
    label_font_scale = 0.5
    label_thickness = 1
    label_color = (0, 255, 255)
    
    cv2.putText(dashboard, "Original + ROI", (10, 20), font, label_font_scale, label_color, label_thickness)
    cv2.putText(dashboard, "BEV", (viz_width + 10, 20), font, label_font_scale, label_color, label_thickness)
    cv2.putText(dashboard, "BEV + CLAHE", (2*viz_width + 10, 20), font, label_font_scale, label_color, label_thickness)
    
    cv2.putText(dashboard, "Mascara Amarela", (10, viz_height + 20), font, label_font_scale, label_color, label_thickness)
    cv2.putText(dashboard, "Mascara Limpa", (viz_width + 10, viz_height + 20), font, label_font_scale, label_color, label_thickness)
    cv2.putText(dashboard, "Faixas Detectadas", (2*viz_width + 10, viz_height + 20), font, label_font_scale, label_color, label_thickness)
    
    return dashboard
