# coding=utf-8
"""
Teste Rápido da Câmera
Verifica se a câmera está funcionando corretamente antes da calibração
"""
import cv2
import numpy as np
import mvsdk
import platform


def test_camera():
    print("="*60)
    print("📷 TESTE DE CÂMERA")
    print("="*60)
    
    # Enumerar câmeras
    DevList = mvsdk.CameraEnumerateDevice()
    nDev = len(DevList)
    
    if nDev < 1:
        print("❌ Nenhuma câmera encontrada!")
        return False
    
    print(f"\n✅ {nDev} câmera(s) encontrada(s):\n")
    for i, DevInfo in enumerate(DevList):
        print(f"{i}: {DevInfo.GetFriendlyName()}")
        print(f"   Porta: {DevInfo.GetPortType()}")
    
    i = 0 if nDev == 1 else int(input("\nSelecione a câmera para teste: "))
    DevInfo = DevList[i]
    
    # Abrir câmera
    try:
        hCamera = mvsdk.CameraInit(DevInfo, -1, -1)
        print(f"\n✅ Câmera inicializada: {DevInfo.GetFriendlyName()}")
    except mvsdk.CameraException as e:
        print(f"❌ Falha ao inicializar ({e.error_code}): {e.message}")
        return False
    
    # Obter capacidades
    cap = mvsdk.CameraGetCapability(hCamera)
    
    print(f"\n📐 Resolução máxima: {cap.sResolutionRange.iWidthMax}x{cap.sResolutionRange.iHeightMax}")
    
    # Configurar câmera
    monoCamera = (cap.sIspCapacity.bMonoSensor != 0)
    print(f"🎨 Tipo: {'Monocromática' if monoCamera else 'Colorida'}")
    
    if monoCamera:
        mvsdk.CameraSetIspOutFormat(hCamera, mvsdk.CAMERA_MEDIA_TYPE_MONO8)
    else:
        mvsdk.CameraSetIspOutFormat(hCamera, mvsdk.CAMERA_MEDIA_TYPE_BGR8)
    
    mvsdk.CameraSetTriggerMode(hCamera, 0)
    mvsdk.CameraSetAeState(hCamera, 0)
    mvsdk.CameraSetExposureTime(hCamera, 30 * 1000)
    
    # Alocar buffer
    FrameBufferSize = cap.sResolutionRange.iWidthMax * cap.sResolutionRange.iHeightMax * (1 if monoCamera else 3)
    pFrameBuffer = mvsdk.CameraAlignMalloc(FrameBufferSize, 16)
    
    # Iniciar captura
    mvsdk.CameraPlay(hCamera)
    
    print("\n🎬 Capturando vídeo... Pressione 'q' para sair\n")
    
    frame_count = 0
    try:
        while True:
            try:
                pRawData, FrameHead = mvsdk.CameraGetImageBuffer(hCamera, 200)
                mvsdk.CameraImageProcess(hCamera, pRawData, pFrameBuffer, FrameHead)
                mvsdk.CameraReleaseImageBuffer(hCamera, pRawData)
                
                if platform.system() == "Windows":
                    mvsdk.CameraFlipFrameBuffer(pFrameBuffer, FrameHead, 1)
                
                frame_data = (mvsdk.c_ubyte * FrameHead.uBytes).from_address(pFrameBuffer)
                frame = np.frombuffer(frame_data, dtype=np.uint8)
                
                channels = 1 if FrameHead.uiMediaType == mvsdk.CAMERA_MEDIA_TYPE_MONO8 else 3
                frame = frame.reshape((FrameHead.iHeight, FrameHead.iWidth, channels))
                
                # Adicionar informações na imagem
                display_frame = frame if channels == 3 else cv2.cvtColor(frame, cv2.COLOR_GRAY2BGR)
                
                cv2.putText(display_frame, f"Frame: {frame_count}", (10, 30),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(display_frame, f"Resolucao: {FrameHead.iWidth}x{FrameHead.iHeight}", (10, 60),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                cv2.putText(display_frame, "Pressione 'q' para sair", (10, 90),
                           cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
                
                cv2.imshow("Teste de Camera", display_frame)
                frame_count += 1
                
                if cv2.waitKey(1) & 0xFF == ord('q'):
                    break
                    
            except mvsdk.CameraException as e:
                if e.error_code != mvsdk.CAMERA_STATUS_TIME_OUT:
                    print(f"❌ Erro ao capturar frame ({e.error_code}): {e.message}")
    
    except KeyboardInterrupt:
        print("\n⚠️ Interrompido pelo usuário")
    
    finally:
        # Limpar
        cv2.destroyAllWindows()
        mvsdk.CameraUnInit(hCamera)
        mvsdk.CameraAlignFree(pFrameBuffer)
        
        print(f"\n✅ Teste concluído! {frame_count} frames capturados")
        print("="*60)
    
    return True


if __name__ == '__main__':
    test_camera()
