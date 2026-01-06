#!/usr/bin/env python3
"""
Script principal para executar a pipeline de detecção de faixas
"""

import sys
import os

# Adiciona o diretório src ao path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from lane_detection import run_pipeline


def main():
    """Função principal"""
    
    print("=" * 60)
    print("🚗 Pipeline de Detecção de Faixas e Guiagem Veicular")
    print("=" * 60)
    print()
    
    # Configuração da fonte de vídeo
    # Opção 1: Webcam
    video_source = 0
    
    # Opção 2: Vídeo de arquivo (descomente e ajuste o caminho)
    # video_source = 'data/raw/test_video.mp4'
    
    # Opção 3: Processar apenas N frames para teste
    # max_frames = 100
    max_frames = None
    
    try:
        # Executa a pipeline
        run_pipeline(video_source=video_source, max_frames=max_frames)
    
    except KeyboardInterrupt:
        print("\n⚠️ Interrompido pelo usuário")
    except Exception as e:
        print(f"\n❌ Erro: {e}")
        import traceback
        traceback.print_exc()
    
    print("\n👋 Programa encerrado")


if __name__ == "__main__":
    main()




