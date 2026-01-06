# 📹 Diretório de Dados Brutos

## Como adicionar seus vídeos de teste

### Opção 1: Arquivo de vídeo local
1. Coloque seu vídeo neste diretório com o nome `test_video.mp4`
2. No notebook, configure: `VIDEO_SOURCE = '../data/raw/test_video.mp4'`

### Opção 2: Download de vídeo de exemplo

#### Vídeos de teste recomendados:

**Dataset público de detecção de faixas:**
- [TuSimple Lane Detection Dataset](https://github.com/TuSimple/tusimple-benchmark)
- [CULane Dataset](https://xingangpan.github.io/projects/CULane.html)
- [BDD100K](https://www.bdd100k.com/)

**Vídeos de teste gratuitos:**
1. **Pexels** (CC0 License): https://www.pexels.com/search/videos/highway%20driving/
2. **Pixabay** (CC0 License): https://pixabay.com/videos/search/road/

#### Exemplo de download com `youtube-dl`:
```bash
# Instale youtube-dl
pip install youtube-dl

# Baixe um vídeo de teste
youtube-dl -f 'bestvideo[height<=720]' -o 'test_video.%(ext)s' <URL>
```

### Opção 3: Webcam
- Configure `VIDEO_SOURCE = 0` no notebook
- Recomendado para testes iniciais de calibração

## 📊 Requisitos do vídeo

### Formato
- **Extensões suportadas:** .mp4, .avi, .mov, .mkv
- **Codec recomendado:** H.264
- **Resolução recomendada:** 640x480 até 1920x1080

### Conteúdo
- ✅ **Ideal:** Pista com faixas amarelas ou brancas visíveis
- ✅ Iluminação consistente
- ✅ Perspectiva de câmera embarcada (dashboard cam)
- ✅ Movimento suave (evite tremores excessivos)

- ❌ **Evite:** Vídeos com:
  - Faixas muito desgastadas ou ausentes
  - Iluminação extremamente variável
  - Muitos obstáculos obstruindo as faixas
  - Qualidade muito baixa (< 360p)

## 🎥 Criando seu próprio vídeo de teste

### Usando smartphone:
1. Monte o celular no painel do carro
2. Grave em modo paisagem (horizontal)
3. Mantenha a câmera estável
4. Escolha uma pista com faixas bem marcadas
5. Evite horários com luz muito forte (meio-dia) ou muito fraca (noite)

### Configurações recomendadas:
- **Resolução:** 1280x720 (720p) ou 1920x1080 (1080p)
- **FPS:** 30 fps
- **Estabilização:** Ativada
- **Formato:** MP4 (H.264)

## 📂 Estrutura esperada
```
data/raw/
├── test_video.mp4          # Seu vídeo principal de teste
├── test_video_day.mp4      # Opcional: teste diurno
├── test_video_night.mp4    # Opcional: teste noturno
└── README.md               # Este arquivo
```

## 🔗 Links Úteis

- [Dashcam Database](https://dashcamtalk.com/forum/) - Exemplos de vídeos de dashcam
- [OpenCV Video Formats](https://docs.opencv.org/4.x/dd/d43/tutorial_py_video_display.html)

---

**Nota:** Este diretório é ignorado pelo Git (`.gitignore`) para evitar versionamento de arquivos grandes.
