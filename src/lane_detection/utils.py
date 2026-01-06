"""
Funções utilitárias para salvar/carregar configurações e análise
"""

import json
import os
import cv2
import numpy as np
import matplotlib.pyplot as plt
from .parameters import PipelineParameters, TemporalLaneHistory
from .video_capture import VideoCapture
from .guidance import process_frame_with_temporal_smoothing


def save_parameter_config(params: PipelineParameters, filename='config/pipeline_params.json'):
    """Salva parâmetros atuais em arquivo JSON"""
    
    config = {
        'roi': {
            'top_left': [params.roi_top_left_x, params.roi_top_left_y],
            'top_right': [params.roi_top_right_x, params.roi_top_right_y],
            'bottom_left': [params.roi_bottom_left_x, params.roi_bottom_left_y],
            'bottom_right': [params.roi_bottom_right_x, params.roi_bottom_right_y]
        },
        'bev': {
            'width': params.bev_width,
            'height': params.bev_height
        },
        'clahe': {
            'clip_limit': params.clahe_clip_limit / 10.0,
            'grid_size': params.clahe_grid_size
        },
        'hsv': {
            'h_range': [params.h_min, params.h_max],
            's_range': [params.s_min, params.s_max],
            'v_range': [params.v_min, params.v_max]
        },
        'morphology': {
            'kernel_size': params.morph_kernel_size,
            'iterations': params.morph_iterations
        },
        'hough': {
            'threshold': params.hough_threshold,
            'min_line_length': params.hough_min_line_length,
            'max_line_gap': params.hough_max_line_gap
        },
        'temporal': {
            'window': params.temporal_window
        }
    }
    
    with open(filename, 'w') as f:
        json.dump(config, f, indent=4)
    
    print(f"✅ Configuração salva em: {filename}")


def load_parameter_config(params: PipelineParameters, filename='config/pipeline_params.json'):
    """Carrega parâmetros de arquivo JSON"""
    
    try:
        with open(filename, 'r') as f:
            config = json.load(f)
        
        # ROI
        params.roi_top_left_x = config['roi']['top_left'][0]
        params.roi_top_left_y = config['roi']['top_left'][1]
        params.roi_top_right_x = config['roi']['top_right'][0]
        params.roi_top_right_y = config['roi']['top_right'][1]
        params.roi_bottom_left_x = config['roi']['bottom_left'][0]
        params.roi_bottom_left_y = config['roi']['bottom_left'][1]
        params.roi_bottom_right_x = config['roi']['bottom_right'][0]
        params.roi_bottom_right_y = config['roi']['bottom_right'][1]
        
        # BEV
        params.bev_width = config['bev']['width']
        params.bev_height = config['bev']['height']
        
        # CLAHE
        params.clahe_clip_limit = int(config['clahe']['clip_limit'] * 10)
        params.clahe_grid_size = config['clahe']['grid_size']
        
        # HSV
        params.h_min = config['hsv']['h_range'][0]
        params.h_max = config['hsv']['h_range'][1]
        params.s_min = config['hsv']['s_range'][0]
        params.s_max = config['hsv']['s_range'][1]
        params.v_min = config['hsv']['v_range'][0]
        params.v_max = config['hsv']['v_range'][1]
        
        # Morfologia
        params.morph_kernel_size = config['morphology']['kernel_size']
        params.morph_iterations = config['morphology']['iterations']
        
        # Hough
        params.hough_threshold = config['hough']['threshold']
        params.hough_min_line_length = config['hough']['min_line_length']
        params.hough_max_line_gap = config['hough']['max_line_gap']
        
        # Temporal
        params.temporal_window = config['temporal']['window']
        
        print(f"✅ Configuração carregada de: {filename}")
    
    except FileNotFoundError:
        print(f"❌ Arquivo não encontrado: {filename}")
    except Exception as e:
        print(f"❌ Erro ao carregar configuração: {e}")


def export_annotated_frames(video_source, params: PipelineParameters, 
                            lane_history: TemporalLaneHistory,
                            output_folder='data/processed/annotated', num_frames=100):
    """
    Exporta frames processados com anotações para geração de dataset.
    
    Args:
        video_source: Fonte do vídeo
        params: Parâmetros da pipeline
        lane_history: Histórico temporal
        output_folder: Pasta de saída
        num_frames: Número de frames a exportar
    """
    
    os.makedirs(output_folder, exist_ok=True)
    
    cap = VideoCapture(video_source)
    cap.open()
    
    print(f"📦 Exportando {num_frames} frames anotados para {output_folder}...")
    
    for i in range(num_frames):
        ret, frame = cap.read()
        if not ret:
            break
        
        # Processa frame
        results = process_frame_with_temporal_smoothing(frame, params, lane_history)
        
        # Salva imagem original
        cv2.imwrite(f"{output_folder}/frame_{i:06d}_original.png", frame)
        
        # Salva BEV com faixas
        cv2.imwrite(f"{output_folder}/frame_{i:06d}_bev_lanes.png", results['bev_with_lanes'])
        
        # Salva máscara
        cv2.imwrite(f"{output_folder}/frame_{i:06d}_mask.png", results['clean_mask'])
        
        if (i + 1) % 10 == 0:
            print(f"  Progresso: {i+1}/{num_frames} frames")
    
    cap.release()
    print(f"✅ Exportação concluída! {i+1} frames salvos.")


def analyze_temporal_history(lane_history: TemporalLaneHistory):
    """Analisa e visualiza estatísticas do histórico temporal"""
    
    if len(lane_history.offset_history) == 0:
        print("⚠️ Histórico vazio. Execute a pipeline primeiro.")
        return
    
    fig, axes = plt.subplots(2, 2, figsize=(12, 8))
    
    # Offset ao longo do tempo
    axes[0, 0].plot(list(lane_history.offset_history))
    axes[0, 0].set_title('Offset Lateral ao Longo do Tempo')
    axes[0, 0].set_xlabel('Frame')
    axes[0, 0].set_ylabel('Offset (pixels)')
    axes[0, 0].grid(True)
    axes[0, 0].axhline(y=0, color='r', linestyle='--', label='Centro')
    axes[0, 0].legend()
    
    # Curvatura ao longo do tempo
    axes[0, 1].plot(list(lane_history.curvature_history))
    axes[0, 1].set_title('Raio de Curvatura ao Longo do Tempo')
    axes[0, 1].set_xlabel('Frame')
    axes[0, 1].set_ylabel('Raio (pixels)')
    axes[0, 1].grid(True)
    
    # Histograma de offset
    axes[1, 0].hist(list(lane_history.offset_history), bins=30, edgecolor='black')
    axes[1, 0].set_title('Distribuição de Offset Lateral')
    axes[1, 0].set_xlabel('Offset (pixels)')
    axes[1, 0].set_ylabel('Frequência')
    axes[1, 0].axvline(x=0, color='r', linestyle='--')
    
    # Confiança das detecções
    left_conf = [lane.confidence for lane in lane_history.left_history]
    right_conf = [lane.confidence for lane in lane_history.right_history]
    
    if left_conf:
        axes[1, 1].plot(left_conf, label='Faixa Esquerda', marker='o')
    if right_conf:
        axes[1, 1].plot(right_conf, label='Faixa Direita', marker='s')
    axes[1, 1].set_title('Confiança das Detecções')
    axes[1, 1].set_xlabel('Frame no Histórico')
    axes[1, 1].set_ylabel('Confiança (0-1)')
    axes[1, 1].legend()
    axes[1, 1].grid(True)
    
    plt.tight_layout()
    plt.show()
    
    # Estatísticas textuais
    print("\n📊 Estatísticas do Histórico Temporal:")
    print(f"   Tamanho do histórico: {len(lane_history.offset_history)} frames")
    print(f"   Offset médio: {np.mean(list(lane_history.offset_history)):.2f} px")
    print(f"   Desvio padrão do offset: {np.std(list(lane_history.offset_history)):.2f} px")
    print(f"   Offset mínimo: {np.min(list(lane_history.offset_history)):.2f} px")
    print(f"   Offset máximo: {np.max(list(lane_history.offset_history)):.2f} px")
    print(f"   Curvatura média: {np.mean(list(lane_history.curvature_history)):.0f} px")
