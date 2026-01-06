# 🐍 Executando a Pipeline em Python

## 📁 Estrutura Criada

```
LaneKeeping_Yolo/
├── src/
│   └── lane_detection/          # Pacote principal
│       ├── __init__.py           # Exportações do módulo
│       ├── parameters.py         # Parâmetros e histórico temporal
│       ├── video_capture.py      # Captura de vídeo
│       ├── transformations.py    # BEV e CLAHE
│       ├── segmentation.py       # Segmentação HSV e morfologia
│       ├── lane_detection.py     # Hough Transform e polinômios
│       ├── guidance.py           # Guiagem e processamento completo
│       ├── visualization.py      # Dashboard e visualização
│       ├── utils.py              # Funções auxiliares
│       └── pipeline.py           # Pipeline principal com GUI
├── main.py                       # Script de execução
├── notebooks/
│   └── lane_detection_pipeline.ipynb  # Notebook original
└── requirements.txt              # Dependências
```

## 🚀 Como Executar

### Opção 1: Executar diretamente
```bash
python main.py
```

### Opção 2: Como módulo Python
```bash
python -m src.lane_detection.pipeline
```

### Opção 3: Importar em seus próprios scripts
```python
from src.lane_detection import run_pipeline

# Webcam
run_pipeline(video_source=0)

# Vídeo
run_pipeline(video_source='data/raw/test_video.mp4')

# Limitar frames
run_pipeline(video_source=0, max_frames=100)
```

## 🎯 Uso Avançado

### Exemplo 1: Pipeline customizada
```python
from src.lane_detection import (
    PipelineParameters,
    TemporalLaneHistory,
    VideoCapture,
    process_frame_with_temporal_smoothing,
    create_dashboard
)

# Cria instâncias
params = PipelineParameters()
lane_history = TemporalLaneHistory(max_history=15)

# Configura parâmetros customizados
params.h_min = 18
params.h_max = 32
params.clahe_clip_limit = 30

# Abre vídeo
cap = VideoCapture(0)
cap.open()

# Processa frames
ret, frame = cap.read()
if ret:
    results = process_frame_with_temporal_smoothing(frame, params, lane_history)
    dashboard = create_dashboard(results, frame, lane_history)
    
cap.release()
```

### Exemplo 2: Salvar/carregar configurações
```python
from src.lane_detection import (
    PipelineParameters,
    save_parameter_config,
    load_parameter_config
)

params = PipelineParameters()

# Configurar parâmetros...
params.roi_top_left_x = 300
params.bev_width = 500

# Salvar
save_parameter_config(params, 'config/my_config.json')

# Carregar
load_parameter_config(params, 'config/my_config.json')
```

### Exemplo 3: Exportar dataset
```python
from src.lane_detection import (
    PipelineParameters,
    TemporalLaneHistory,
    export_annotated_frames
)

params = PipelineParameters()
lane_history = TemporalLaneHistory()

export_annotated_frames(
    video_source='data/raw/test_video.mp4',
    params=params,
    lane_history=lane_history,
    output_folder='data/processed/my_dataset',
    num_frames=200
)
```

### Exemplo 4: Análise de histórico
```python
from src.lane_detection import (
    TemporalLaneHistory,
    analyze_temporal_history
)

lane_history = TemporalLaneHistory()

# ... após processar vídeo ...

analyze_temporal_history(lane_history)  # Gera gráficos
```

## 🎮 Controles (durante execução)

- **'q'** — Sair
- **'c'** — 💾 Salvar configuração
- **'l'** — 📂 Carregar configuração
- **'r'** — Resetar histórico temporal
- **'s'** — Salvar screenshot
- **'i'** — Reinicializar ROI
- **ESPAÇO** — Pausar/Continuar

## 🔧 Diferenças do Notebook

### ✅ Vantagens da versão Python:
1. **Modular** — Código organizado em módulos separados
2. **Reutilizável** — Fácil de importar em outros projetos
3. **Manutenível** — Cada arquivo tem responsabilidade única
4. **Escalável** — Pode ser extendido facilmente
5. **Testável** — Mais fácil de criar testes unitários
6. **Performance** — Sem overhead do Jupyter

### 📓 Quando usar o Notebook:
- Experimentação rápida
- Documentação interativa
- Apresentações acadêmicas
- Visualização de dados passo a passo

### 🐍 Quando usar scripts Python:
- Produção
- Integração com outros sistemas
- Processamento batch de múltiplos vídeos
- Deploy em servidores

## 📚 Estrutura dos Módulos

### `parameters.py`
Classes para gerenciar parâmetros e histórico temporal:
- `PipelineParameters` — Todos os parâmetros configuráveis
- `TemporalLaneHistory` — Histórico com suavização
- `LaneDetection` — Estrutura de uma detecção

### `transformations.py`
Transformações de imagem:
- `apply_birds_eye_view()` — Transformação perspectiva
- `draw_roi_overlay()` — Desenha ROI na imagem
- `apply_clahe()` — Normalização de iluminação

### `segmentation.py`
Segmentação de faixas:
- `segment_yellow_lanes()` — Threshold HSV
- `segment_white_lanes()` — Fallback para branco
- `morphological_operations()` — Limpeza morfológica

### `lane_detection.py`
Detecção e ajuste:
- `detect_lane_lines()` — Hough Transform
- `fit_polynomial_lane()` — Ajuste polinomial
- `calculate_curvature()` — Cálculo de curvatura
- `draw_lane_overlay()` — Desenha faixas

### `guidance.py`
Guiagem veicular:
- `calculate_vehicle_guidance()` — Offset e comando
- `process_frame_with_temporal_smoothing()` — Pipeline completa

### `visualization.py`
Sistema de visualização:
- `create_dashboard()` — Dashboard multi-view

### `utils.py`
Funções auxiliares:
- `save_parameter_config()` — Salva JSON
- `load_parameter_config()` — Carrega JSON
- `export_annotated_frames()` — Exporta dataset
- `analyze_temporal_history()` — Análise estatística

### `pipeline.py`
Orquestração:
- `run_pipeline()` — Loop principal com GUI
- `create_trackbars()` — Cria interface
- `update_parameters()` — Atualiza parâmetros

## 🎓 Uso Acadêmico

### Para pesquisa:
```python
# Testar diferentes configurações
configs = [
    ('dia', {'h_min': 18, 'h_max': 32}),
    ('noite', {'h_min': 0, 'h_max': 179, 'v_min': 200}),
]

for name, config in configs:
    params = PipelineParameters()
    for key, value in config.items():
        setattr(params, key, value)
    
    # Processar e avaliar...
```

### Para artigos:
- Módulos podem ser citados individualmente
- Código facilmente reproduzível
- Parâmetros explicitamente documentados

## 🚀 Próximos Passos

1. **Criar testes unitários** em `tests/`
2. **Adicionar CI/CD** para validação automática
3. **Dockerizar** para portabilidade
4. **Otimizar performance** com Numba/Cython
5. **Adicionar logging** estruturado

---

**Agora você tem duas opções:**
- 📓 **Notebook** para experimentação
- 🐍 **Scripts Python** para produção

Ambos compartilham o mesmo código base! 🎉
