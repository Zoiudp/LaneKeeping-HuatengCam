# 🚀 Guia de Início Rápido

## 📦 Instalação

### 1. Clone o repositório (se aplicável)
```bash
git clone <seu-repositorio>
cd LaneKeeping_Yolo
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. Inicie o Jupyter Notebook
```bash
jupyter notebook notebooks/lane_detection_pipeline.ipynb
```

## 🎬 Primeira Execução

### Opção A: Webcam (recomendado para testes)
1. Abra o notebook
2. Execute todas as células até a seção 13
3. Na última célula, deixe `video_source=0`
4. Execute e aguarde a inicialização
5. Use as trackbars para calibrar

### Opção B: Arquivo de vídeo
1. Coloque seu vídeo em `data/raw/test_video.mp4`
2. Na célula de execução, altere para:
   ```python
   run_pipeline(video_source='../data/raw/test_video.mp4')
   ```
3. Execute

## 🎛️ Calibração Rápida

### Para faixas amarelas em dia ensolarado:
```
ROI: Ajuste manualmente para cobrir a pista
BEV Width: 400
BEV Height: 600
CLAHE Clip Limit: 20
H Min/Max: 15/35
S Min/Max: 80/255
V Min/Max: 150/255
Hough Threshold: 30
```

### Para faixas brancas:
- Modifique a função `segment_yellow_lanes` para usar `segment_white_lanes`
- Ou ajuste HSV para branco: H(0-179), S(0-30), V(200-255)

## 🎮 Controles Durante Execução

- **Q**: Sair
- **R**: Resetar histórico temporal
- **S**: Salvar frame atual
- **ESPAÇO**: Pausar/Continuar

## 📊 Salvar Sua Configuração

Depois de calibrar, execute:
```python
save_parameter_config()
```

Para carregar depois:
```python
load_parameter_config()
```

## ⚠️ Problemas Comuns

### "Nenhuma faixa detectada"
- Ajuste a ROI para cobrir apenas a área da pista
- Verifique os valores HSV (use trackbars)
- Aumente CLAHE Clip Limit

### "Pipeline muito lenta"
- Reduza BEV Width/Height
- Reduza resolução do vídeo de entrada
- Aumente Hough Threshold

### "Detecção instável"
- Aumente Temporal Window (15-20)
- Aumente Morph Iterations (2-3)

## 📚 Próximos Passos

1. Leia a seção 14 (Fundamentos Teóricos) para entender a teoria
2. Leia a seção 15 (Troubleshooting) para dicas avançadas
3. Experimente as funções auxiliares da seção 16
4. Exporte datasets anotados com `export_annotated_frames()`

## 🎓 Uso Acadêmico

Este notebook é perfeito para:
- Trabalhos de graduação
- Artigos científicos
- Aulas práticas
- Prototipagem de algoritmos

**Boa sorte! 🚗💨**
