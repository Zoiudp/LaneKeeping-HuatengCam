# 🚗 Pipeline de Detecção de Faixas e Guiagem Veicular

## 📋 Descrição

Pipeline acadêmica mínima e modular para detecção de faixas e guiagem veicular usando técnicas clássicas de Visão Computacional.

## 🎯 Funcionalidades

- ✅ Entrada de vídeo ou webcam em tempo real
- ✅ Transformação Bird's Eye View (BEV) com ROI configurável
- ✅ Pré-processamento com CLAHE para normalização de iluminação
- ✅ Segmentação de faixas amarelas no espaço HSV
- ✅ Detecção de duas faixas com validação geométrica
- ✅ Estimativa de curvatura da pista
- ✅ Cálculo de offset lateral do veículo
- ✅ Lógica de guiagem (ESQUERDA/DIREITA/RETO)
- ✅ Sistema de histórico temporal para suavização
- ✅ GUI interativa com trackbars OpenCV

## 🚀 Instalação

```bash
pip install -r requirements.txt
```

### ⚙️ Configuração de Ambiente

1. Copie o arquivo de exemplo de variáveis de ambiente:
```bash
cp .env.example .env
```

2. Edite o arquivo `.env` com suas configurações específicas:
   - Configurações da câmera (índice, resolução, FPS)
   - Caminhos para modelos e calibração
   - Parâmetros de processamento
   - Configurações de debug e visualização

3. O arquivo `.env` não será commitado no Git (está no `.gitignore`)

## 📖 Uso

1. Coloque seu vídeo de teste em `data/raw/` (ou use webcam)
2. Abra o notebook: `jupyter notebook notebooks/lane_detection_pipeline.ipynb`
3. Execute as células sequencialmente
4. Ajuste os parâmetros usando as trackbars interativas

## 📁 Estrutura do Projeto

```
LaneKeeping_Yolo/
├── data/
│   ├── raw/              # Vídeos e imagens originais
│   └── processed/        # Frames processados
├── config/               # Arquivos de configuração
├── notebooks/
│   └── lane_detection_pipeline.ipynb  # Notebook principal
├── requirements.txt
└── README.md
```

## 🎓 Objetivo Acadêmico

Este projeto é voltado para:
- Validação de conceitos de Visão Computacional
- Geração de anotações para datasets
- Calibração visual de parâmetros
- Estudo de restrições geométricas de faixas

**Nota:** Foco em clareza didática e experimentação, não em desempenho de produção.
