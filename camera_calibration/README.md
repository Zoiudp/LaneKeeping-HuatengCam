# 📷 Camera Calibration - Guia Completo

Este módulo fornece calibração completa de câmeras usando o SDK da sua câmera integrado com OpenCV.

## 📁 Estrutura

```
camera_calibration/
├── monocular_calibration.py   # Calibração de câmera única
├── stereo_calibration.py      # Calibração de par estéreo
└── README.md                   # Este arquivo
```

---

## 🎯 Calibração Monocular

### O que é?
Determina os **parâmetros intrínsecos** de uma única câmera:
- **Matriz da câmera (K)**: distância focal (fx, fy) e centro óptico (cx, cy)
- **Coeficientes de distorção**: k1, k2, p1, p2, k3 (distorção radial e tangencial)

### Quando usar?
- Corrigir distorção de lente
- Medições precisas em imagens
- Pré-requisito para calibração estéreo
- Reconstrução 3D monocular

### Como executar?

```bash
cd camera_calibration
python monocular_calibration.py
```

### Passo a passo:

1. **Prepare o tabuleiro de xadrez**
   - Imprima um tabuleiro de xadrez calibrado
   - Tamanho recomendado: 9x6 cantos internos
   - Cole em superfície plana e rígida
   - Meça o tamanho dos quadrados (ex: 25mm)

2. **Configure os parâmetros**
   ```
   Número de cantos internos (colunas) [padrão: 9]: 9
   Número de cantos internos (linhas) [padrão: 6]: 6
   Tamanho do quadrado em mm [padrão: 25.0]: 25.0
   Número de imagens para captura [padrão: 20]: 20
   ```

3. **Capture as imagens**
   - Posicione o tabuleiro em diferentes ângulos e distâncias
   - Quando detectado (verde), pressione **ESPAÇO**
   - Varie as posições:
     - Centro, cantos, bordas
     - Próximo e distante
     - Diferentes inclinações (pitch, yaw, roll)
   - Pressione **'q'** para cancelar
   - Pressione **'r'** para reiniciar

4. **Resultados**
   - Matriz da câmera e coeficientes salvos em `camera_calibration_mono.json`
   - Imagens capturadas em `calibration_images/`
   - Erro de reprojeção médio exibido

5. **Teste a correção**
   - Opção de testar distorção em tempo real
   - Comparação lado a lado: original vs. corrigida

### Resultado esperado:

```json
{
    "calibration_date": "2026-01-04 10:30:00",
    "chessboard_size": [9, 6],
    "square_size": 25.0,
    "image_size": [1920, 1080],
    "camera_matrix": [
        [1500.0, 0.0, 960.0],
        [0.0, 1500.0, 540.0],
        [0.0, 0.0, 1.0]
    ],
    "distortion_coefficients": [
        [-0.35, 0.15, 0.001, 0.001, -0.05]
    ],
    "num_images": 20,
    "reprojection_error": 0.42
}
```

---

## 👓 Calibração Estéreo

### O que é?
Determina os **parâmetros extrínsecos** entre duas câmeras:
- **Matriz de rotação (R)**: orientação relativa
- **Vetor de translação (T)**: posição relativa (baseline)
- **Matrizes de retificação**: para visão estéreo retificada

### Quando usar?
- Visão estéreo
- Mapa de disparidade
- Reconstrução 3D
- Medição de profundidade
- Detecção de obstáculos

### Como executar?

```bash
cd camera_calibration
python stereo_calibration.py
```

### Passo a passo:

1. **Configure os parâmetros**
   ```
   Número de cantos internos (colunas) [padrão: 9]: 9
   Número de cantos internos (linhas) [padrão: 6]: 6
   Tamanho do quadrado em mm [padrão: 25.0]: 25.0
   Número de pares de imagens [padrão: 20]: 20
   ```

2. **Selecione as câmeras**
   ```
   0: Camera_Left USB3.0
   1: Camera_Right USB3.0
   
   Selecione a câmera ESQUERDA: 0
   Selecione a câmera DIREITA: 1
   ```

3. **Calibrações monoculares (opcional)**
   - Se já fez calibração monocular de ambas, carregue os arquivos
   - Senão, será feita automaticamente durante calibração estéreo
   ```
   Usar calibrações monoculares prévias? (s/n): s
   Arquivo da câmera esquerda: camera_left_mono.json
   Arquivo da câmera direita: camera_right_mono.json
   ```

4. **Capture os pares**
   - ⚠️ **CRÍTICO**: O tabuleiro deve estar visível em **AMBAS** as câmeras
   - Quando detectado em ambas (verde), pressione **ESPAÇO**
   - Varie as posições no espaço 3D compartilhado
   - Mantenha o tabuleiro em ângulos que ambas enxergam

5. **Resultados**
   - Parâmetros salvos em `stereo_calibration.json`
   - Pares capturados em `stereo_calibration_images/left/` e `right/`
   - Baseline (distância entre câmeras) exibido

6. **Teste a retificação**
   - Visualiza imagens retificadas lado a lado
   - Linhas horizontais devem estar alinhadas
   - Verifica qualidade da calibração

### Resultado esperado:

```json
{
    "calibration_date": "2026-01-04 11:00:00",
    "baseline_mm": 120.5,
    "rotation_matrix": [
        [0.999, -0.001, 0.002],
        [0.001, 0.999, -0.003],
        [-0.002, 0.003, 0.999]
    ],
    "translation_vector": [
        [120.5],
        [0.2],
        [0.1]
    ],
    ...
}
```

---

## 📊 Qualidade da Calibração

### Erro de Reprojeção
- **< 0.3 pixels**: Excelente ✅
- **0.3 - 0.5 pixels**: Bom ✅
- **0.5 - 1.0 pixels**: Aceitável ⚠️
- **> 1.0 pixels**: Ruim, recalibre ❌

### Dicas para melhor calibração:

1. **Iluminação**
   - Uniforme e estável
   - Evite sombras no tabuleiro
   - Sem reflexos especulares

2. **Tabuleiro de xadrez**
   - Plano e rígido
   - Impressão de alta qualidade
   - Cantos bem definidos
   - Tamanho adequado ao campo de visão

3. **Posições de captura**
   - Variar distâncias (perto e longe)
   - Cobrir toda a área da imagem
   - Diferentes inclinações
   - Mínimo 15-20 imagens (monocular)
   - Mínimo 20-30 pares (estéreo)

4. **Câmera**
   - Foco fixo (não autofocus)
   - Exposição manual
   - Manter câmera parada durante captura
   - Resolução máxima

---

## 🔧 Integração com Lane Detection

### Usar calibração monocular:

```python
import json
import cv2
import numpy as np

# Carregar calibração
with open('camera_calibration_mono.json', 'r') as f:
    calib = json.load(f)

camera_matrix = np.array(calib['camera_matrix'])
dist_coeffs = np.array(calib['distortion_coefficients'])

# Corrigir distorção em cada frame
frame_undistorted = cv2.undistort(frame, camera_matrix, dist_coeffs)

# Ou calcular mapas de remapeamento uma vez
h, w = frame.shape[:2]
newcameramtx, roi = cv2.getOptimalNewCameraMatrix(
    camera_matrix, dist_coeffs, (w, h), 1, (w, h)
)

mapx, mapy = cv2.initUndistortRectifyMap(
    camera_matrix, dist_coeffs, None, newcameramtx, (w, h), cv2.CV_16SC2
)

# Depois, em cada frame (mais rápido):
frame_undistorted = cv2.remap(frame, mapx, mapy, cv2.INTER_LINEAR)
```

### Usar calibração estéreo:

```python
import json
import cv2
import numpy as np

# Carregar calibração estéreo
with open('stereo_calibration.json', 'r') as f:
    calib = json.load(f)

# Extrair parâmetros
K1 = np.array(calib['camera_matrix_left'])
D1 = np.array(calib['distortion_coefficients_left'])
K2 = np.array(calib['camera_matrix_right'])
D2 = np.array(calib['distortion_coefficients_right'])
R1 = np.array(calib['rectification_left'])
R2 = np.array(calib['rectification_right'])
P1 = np.array(calib['projection_left'])
P2 = np.array(calib['projection_right'])
Q = np.array(calib['disparity_to_depth_matrix'])

image_size = tuple(calib['image_size'])

# Calcular mapas de retificação
map1_left, map2_left = cv2.initUndistortRectifyMap(
    K1, D1, R1, P1, image_size, cv2.CV_16SC2
)
map1_right, map2_right = cv2.initUndistortRectifyMap(
    K2, D2, R2, P2, image_size, cv2.CV_16SC2
)

# Retificar frames
left_rectified = cv2.remap(frame_left, map1_left, map2_left, cv2.INTER_LINEAR)
right_rectified = cv2.remap(frame_right, map1_right, map2_right, cv2.INTER_LINEAR)

# Calcular mapa de disparidade
stereo = cv2.StereoSGBM_create(
    minDisparity=0,
    numDisparities=16*10,  # Deve ser divisível por 16
    blockSize=5,
    P1=8*3*5**2,
    P2=32*3*5**2,
    disp12MaxDiff=1,
    uniquenessRatio=10,
    speckleWindowSize=100,
    speckleRange=32
)

disparity = stereo.compute(left_rectified, right_rectified).astype(np.float32) / 16.0

# Reconstruir 3D
points_3D = cv2.reprojectImageTo3D(disparity, Q)
```

---

## 📚 Teoria

### Modelo de Câmera Pinhole

```
[u]   [fx  0  cx]   [X]
[v] = [ 0 fy cy] * [Y]
[1]   [ 0  0  1]   [Z]
```

Onde:
- (u, v): coordenadas na imagem (pixels)
- (X, Y, Z): coordenadas no mundo 3D
- fx, fy: distância focal em pixels
- cx, cy: centro óptico (principal point)

### Distorção de Lente

**Radial** (barril/almofada):
```
x_distorted = x(1 + k1*r² + k2*r⁴ + k3*r⁶)
y_distorted = y(1 + k1*r² + k2*r⁴ + k3*r⁶)
```

**Tangencial** (desalinhamento de lente):
```
x_distorted = x + [2*p1*xy + p2*(r² + 2x²)]
y_distorted = y + [p1*(r² + 2y²) + 2*p2*xy]
```

### Geometria Estéreo

```
P_right = R * P_left + T
```

Onde:
- R: matriz de rotação 3x3
- T: vetor de translação 3x1 (baseline)
- P_left, P_right: pontos no sistema de cada câmera

**Disparidade**:
```
disparity = x_left - x_right
depth = (focal_length * baseline) / disparity
```

---

## ⚠️ Troubleshooting

### Tabuleiro não detectado
- Verificar iluminação
- Ajustar foco
- Verificar tamanho do tabuleiro (preencher 40-60% da imagem)
- Aumentar contraste

### Erro de reprojeção alto
- Capturar mais imagens
- Variar mais as posições
- Verificar se tabuleiro está plano
- Recalibrar com melhor iluminação

### Retificação estéreo desalinhada
- Verificar se baseline foi medido corretamente
- Capturar mais pares de imagens
- Garantir que tabuleiro foi visível em ambas as câmeras
- Sincronizar melhor a captura

### Câmera não encontrada
- Verificar conexão USB
- Instalar drivers do fabricante
- Verificar se `mvsdk.py` está no PATH
- Testar com `cv_grab.py` fornecido pelo fabricante

---

## 📖 Referências

- [OpenCV Camera Calibration](https://docs.opencv.org/4.x/dc/dbb/tutorial_py_calibration.html)
- [OpenCV Stereo Calibration](https://docs.opencv.org/4.x/dd/d53/tutorial_py_depthmap.html)
- Zhang, Z. (2000). "A flexible new technique for camera calibration"
- Hartley, R. & Zisserman, A. (2004). "Multiple View Geometry in Computer Vision"

---

## 🚀 Próximos Passos

Após calibração:
1. ✅ Integrar correção de distorção no pipeline de lane detection
2. ✅ Usar calibração estéreo para detecção 3D de faixas
3. ✅ Calcular distância real até as faixas
4. ✅ Melhorar precisão da guiagem veicular
5. ✅ Salvar parâmetros no `config/pipeline_params_default.json`

---

**Boa calibração! 📷✨**
