"""
Pipeline de Detecção de Faixas e Guiagem Veicular
Pipeline acadêmica modular para detecção de faixas usando Visão Computacional clássica
"""

__version__ = "1.0.0"
__author__ = "Pipeline Acadêmica de Visão Computacional"

from .parameters import PipelineParameters, TemporalLaneHistory, LaneDetection
from .video_capture import VideoCapture
from .transformations import apply_birds_eye_view, draw_roi_overlay, apply_clahe
from .segmentation import segment_yellow_lanes, segment_white_lanes, morphological_operations
from .lane_detection import detect_lane_lines, draw_lane_overlay
from .guidance import calculate_vehicle_guidance, process_frame_with_temporal_smoothing
from .visualization import create_dashboard
from .pipeline import run_pipeline
from .utils import save_parameter_config, load_parameter_config, export_annotated_frames, analyze_temporal_history

__all__ = [
    'PipelineParameters',
    'TemporalLaneHistory',
    'LaneDetection',
    'VideoCapture',
    'apply_birds_eye_view',
    'draw_roi_overlay',
    'apply_clahe',
    'segment_yellow_lanes',
    'segment_white_lanes',
    'morphological_operations',
    'detect_lane_lines',
    'draw_lane_overlay',
    'calculate_vehicle_guidance',
    'process_frame_with_temporal_smoothing',
    'create_dashboard',
    'run_pipeline',
    'save_parameter_config',
    'load_parameter_config',
    'export_annotated_frames',
    'analyze_temporal_history',
]
