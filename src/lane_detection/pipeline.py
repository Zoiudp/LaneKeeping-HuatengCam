"""
Pipeline principal com GUI interativa usando trackbars OpenCV
"""

import cv2
import time
from .parameters import PipelineParameters, TemporalLaneHistory
from .video_capture import VideoCapture
from .guidance import process_frame_with_temporal_smoothing
from .visualization import create_dashboard
from .utils import save_parameter_config, load_parameter_config


def nothing(x):
    """Callback vazia para trackbars"""
    pass


def create_trackbars(params: PipelineParameters, video_width=1920, video_height=1080):
    """
    Cria janela com todas as trackbars de configuração.
    
    Args:
        params: Parâmetros da pipeline
        video_width: Largura do vídeo (para limitar trackbars de coordenadas X)
        video_height: Altura do vídeo (para limitar trackbars de coordenadas Y)
    """
    
    # Atualiza resolução nos parâmetros
    params.video_width = video_width
    params.video_height = video_height
    
    cv2.namedWindow('Parâmetros da Pipeline', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Parâmetros da Pipeline', 500, 800)
    
    # Trackbars ROI com limites baseados na resolução do vídeo
    cv2.createTrackbar('ROI Top Left X', 'Parâmetros da Pipeline', params.roi_top_left_x, video_width, nothing)
    cv2.createTrackbar('ROI Top Left Y', 'Parâmetros da Pipeline', params.roi_top_left_y, video_height, nothing)
    cv2.createTrackbar('ROI Top Right X', 'Parâmetros da Pipeline', params.roi_top_right_x, video_width, nothing)
    cv2.createTrackbar('ROI Top Right Y', 'Parâmetros da Pipeline', params.roi_top_right_y, video_height, nothing)
    cv2.createTrackbar('ROI Bottom Left X', 'Parâmetros da Pipeline', params.roi_bottom_left_x, video_width, nothing)
    cv2.createTrackbar('ROI Bottom Left Y', 'Parâmetros da Pipeline', params.roi_bottom_left_y, video_height, nothing)
    cv2.createTrackbar('ROI Bottom Right X', 'Parâmetros da Pipeline', params.roi_bottom_right_x, video_width, nothing)
    cv2.createTrackbar('ROI Bottom Right Y', 'Parâmetros da Pipeline', params.roi_bottom_right_y, video_height, nothing)
    
    # Trackbars BEV
    cv2.createTrackbar('BEV Width', 'Parâmetros da Pipeline', params.bev_width, 800, nothing)
    cv2.createTrackbar('BEV Height', 'Parâmetros da Pipeline', params.bev_height, 1000, nothing)
    
    # Trackbars CLAHE
    cv2.createTrackbar('CLAHE Clip Limit x10', 'Parâmetros da Pipeline', params.clahe_clip_limit, 100, nothing)
    cv2.createTrackbar('CLAHE Grid Size', 'Parâmetros da Pipeline', params.clahe_grid_size, 16, nothing)
    
    # Trackbars HSV
    cv2.createTrackbar('H Min', 'Parâmetros da Pipeline', params.h_min, 179, nothing)
    cv2.createTrackbar('H Max', 'Parâmetros da Pipeline', params.h_max, 179, nothing)
    cv2.createTrackbar('S Min', 'Parâmetros da Pipeline', params.s_min, 255, nothing)
    cv2.createTrackbar('S Max', 'Parâmetros da Pipeline', params.s_max, 255, nothing)
    cv2.createTrackbar('V Min', 'Parâmetros da Pipeline', params.v_min, 255, nothing)
    cv2.createTrackbar('V Max', 'Parâmetros da Pipeline', params.v_max, 255, nothing)
    
    # Trackbars Morfologia
    cv2.createTrackbar('Morph Kernel', 'Parâmetros da Pipeline', params.morph_kernel_size, 15, nothing)
    cv2.createTrackbar('Morph Iterations', 'Parâmetros da Pipeline', params.morph_iterations, 5, nothing)
    
    # Trackbars Hough
    cv2.createTrackbar('Hough Threshold', 'Parâmetros da Pipeline', params.hough_threshold, 150, nothing)
    cv2.createTrackbar('Hough Min Length', 'Parâmetros da Pipeline', params.hough_min_line_length, 200, nothing)
    cv2.createTrackbar('Hough Max Gap', 'Parâmetros da Pipeline', params.hough_max_line_gap, 200, nothing)
    
    # Trackbar Histórico Temporal
    cv2.createTrackbar('Temporal Window', 'Parâmetros da Pipeline', params.temporal_window, 30, nothing)
    
    print("✅ Trackbars criadas! Use a janela 'Parâmetros da Pipeline' para ajustar em tempo real.")
    print(f"📐 Resolução do vídeo: {video_width}x{video_height}")


def update_parameters(params: PipelineParameters):
    """Atualiza os parâmetros a partir dos valores das trackbars"""
    
    # ROI
    params.roi_top_left_x = cv2.getTrackbarPos('ROI Top Left X', 'Parâmetros da Pipeline')
    params.roi_top_left_y = cv2.getTrackbarPos('ROI Top Left Y', 'Parâmetros da Pipeline')
    params.roi_top_right_x = cv2.getTrackbarPos('ROI Top Right X', 'Parâmetros da Pipeline')
    params.roi_top_right_y = cv2.getTrackbarPos('ROI Top Right Y', 'Parâmetros da Pipeline')
    params.roi_bottom_left_x = cv2.getTrackbarPos('ROI Bottom Left X', 'Parâmetros da Pipeline')
    params.roi_bottom_left_y = cv2.getTrackbarPos('ROI Bottom Left Y', 'Parâmetros da Pipeline')
    params.roi_bottom_right_x = cv2.getTrackbarPos('ROI Bottom Right X', 'Parâmetros da Pipeline')
    params.roi_bottom_right_y = cv2.getTrackbarPos('ROI Bottom Right Y', 'Parâmetros da Pipeline')
    
    # BEV
    params.bev_width = max(100, cv2.getTrackbarPos('BEV Width', 'Parâmetros da Pipeline'))
    params.bev_height = max(100, cv2.getTrackbarPos('BEV Height', 'Parâmetros da Pipeline'))
    
    # CLAHE
    params.clahe_clip_limit = cv2.getTrackbarPos('CLAHE Clip Limit x10', 'Parâmetros da Pipeline')
    params.clahe_grid_size = max(1, cv2.getTrackbarPos('CLAHE Grid Size', 'Parâmetros da Pipeline'))
    
    # HSV
    params.h_min = cv2.getTrackbarPos('H Min', 'Parâmetros da Pipeline')
    params.h_max = cv2.getTrackbarPos('H Max', 'Parâmetros da Pipeline')
    params.s_min = cv2.getTrackbarPos('S Min', 'Parâmetros da Pipeline')
    params.s_max = cv2.getTrackbarPos('S Max', 'Parâmetros da Pipeline')
    params.v_min = cv2.getTrackbarPos('V Min', 'Parâmetros da Pipeline')
    params.v_max = cv2.getTrackbarPos('V Max', 'Parâmetros da Pipeline')
    
    # Morfologia
    params.morph_kernel_size = max(1, cv2.getTrackbarPos('Morph Kernel', 'Parâmetros da Pipeline'))
    params.morph_iterations = max(1, cv2.getTrackbarPos('Morph Iterations', 'Parâmetros da Pipeline'))
    
    # Hough
    params.hough_threshold = max(1, cv2.getTrackbarPos('Hough Threshold', 'Parâmetros da Pipeline'))
    params.hough_min_line_length = max(1, cv2.getTrackbarPos('Hough Min Length', 'Parâmetros da Pipeline'))
    params.hough_max_line_gap = cv2.getTrackbarPos('Hough Max Gap', 'Parâmetros da Pipeline')
    
    # Temporal
    params.temporal_window = max(1, cv2.getTrackbarPos('Temporal Window', 'Parâmetros da Pipeline'))


def run_pipeline(video_source=0, max_frames=None):
    """
    Executa a pipeline completa de detecção de faixas.
    
    Args:
        video_source: 0 para webcam ou caminho para vídeo
        max_frames: Número máximo de frames a processar (None = infinito)
    
    Controles:
        - 'q': Sair
        - 'r': Resetar histórico temporal
        - 's': Salvar frame atual
        - 'c': Salvar configuração dos parâmetros
        - 'l': Carregar configuração salva
        - 'i': Reinicializar ROI automaticamente
        - ESPAÇO: Pausar/Continuar
    """
    
    print("🚀 Iniciando pipeline de detecção de faixas...")
    print("\n📋 Controles:")
    print("  - 'q': Sair")
    print("  - 'r': Resetar histórico temporal")
    print("  - 's': Salvar frame atual")
    print("  - 'c': Salvar configuração")
    print("  - 'l': Carregar configuração")
    print("  - 'i': Reinicializar ROI")
    print("  - ESPAÇO: Pausar/Continuar")
    print("\n⏳ Aguarde a inicialização...\n")
    
    # Cria instâncias
    params = PipelineParameters()
    lane_history = TemporalLaneHistory(max_history=10)
    
    # Abre vídeo
    cap = VideoCapture(video_source)
    cap.open()
    
    # Obtém resolução
    video_width = cap.frame_width
    video_height = cap.frame_height
    
    # Inicializa ROI
    params.initialize_roi_for_resolution(video_width, video_height)
    
    # Cria trackbars
    create_trackbars(params, video_width, video_height)
    
    # Janela de visualização
    cv2.namedWindow('Dashboard - Pipeline Completa', cv2.WINDOW_NORMAL)
    cv2.resizeWindow('Dashboard - Pipeline Completa', 1200, 700)
    
    frame_count = 0
    paused = False
    fps_start_time = time.time()
    fps_counter = 0
    current_fps = 0
    
    print("✅ Pipeline iniciada!\n")
    
    try:
        while True:
            if not paused:
                ret, frame = cap.read()
                
                if not ret:
                    print("⚠️ Fim do vídeo")
                    break
                
                # Atualiza parâmetros
                update_parameters(params)
                
                # Processa frame
                results = process_frame_with_temporal_smoothing(frame, params, lane_history)
                
                # Dashboard
                dashboard = create_dashboard(results, frame, lane_history)
                
                # FPS
                fps_counter += 1
                if time.time() - fps_start_time >= 1.0:
                    current_fps = fps_counter
                    fps_counter = 0
                    fps_start_time = time.time()
                
                cv2.putText(dashboard, f"FPS: {current_fps}", (dashboard.shape[1] - 150, 30), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.6, (0, 255, 0), 2)
                cv2.putText(dashboard, f"Res: {video_width}x{video_height}", (dashboard.shape[1] - 150, 60), 
                           cv2.FONT_HERSHEY_SIMPLEX, 0.5, (255, 255, 255), 1)
                
                cv2.imshow('Dashboard - Pipeline Completa', dashboard)
                
                frame_count += 1
                
                if max_frames and frame_count >= max_frames:
                    break
            
            # Teclas
            key = cv2.waitKey(1) & 0xFF
            
            if key == ord('q'):
                break
            elif key == ord('r'):
                lane_history.reset()
                print("🔄 Histórico resetado")
            elif key == ord('s'):
                filename = f"data/processed/frame_{frame_count:06d}.png"
                cv2.imwrite(filename, dashboard)
                print(f"💾 Frame salvo: {filename}")
            elif key == ord('c'):
                save_parameter_config(params)
            elif key == ord('l'):
                load_parameter_config(params)
                # Atualiza trackbars
                cv2.setTrackbarPos('ROI Top Left X', 'Parâmetros da Pipeline', params.roi_top_left_x)
                cv2.setTrackbarPos('ROI Top Left Y', 'Parâmetros da Pipeline', params.roi_top_left_y)
                cv2.setTrackbarPos('ROI Top Right X', 'Parâmetros da Pipeline', params.roi_top_right_x)
                cv2.setTrackbarPos('ROI Top Right Y', 'Parâmetros da Pipeline', params.roi_top_right_y)
                cv2.setTrackbarPos('ROI Bottom Left X', 'Parâmetros da Pipeline', params.roi_bottom_left_x)
                cv2.setTrackbarPos('ROI Bottom Left Y', 'Parâmetros da Pipeline', params.roi_bottom_left_y)
                cv2.setTrackbarPos('ROI Bottom Right X', 'Parâmetros da Pipeline', params.roi_bottom_right_x)
                cv2.setTrackbarPos('ROI Bottom Right Y', 'Parâmetros da Pipeline', params.roi_bottom_right_y)
            elif key == ord('i'):
                params.initialize_roi_for_resolution(video_width, video_height)
                print("🎯 ROI reinicializada")
            elif key == ord(' '):
                paused = not paused
                print("⏸️ PAUSADO" if paused else "▶️ RETOMADO")
    
    except KeyboardInterrupt:
        print("\n⚠️ Interrompido")
    
    finally:
        cap.release()
        cv2.destroyAllWindows()
        print(f"\n✅ Pipeline encerrada! Frames processados: {frame_count}")
