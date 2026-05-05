import whisper
import os
import time
import shutil
import asyncio
import edge_tts
import subprocess
import tkinter as tk
from tkinter import filedialog
from pydub import AudioSegment

async def gerar_segmento_audio(texto, caminho_output):
    """Gera o áudio de cada frase usando a voz neural"""
    VOICE = "pt-BR-FranciscaNeural"
    communicate = edge_tts.Communicate(texto, VOICE)
    await communicate.save(caminho_output)

def selecionar_pasta():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    pasta = filedialog.askdirectory(title='Selecione a pasta de trabalho')
    root.destroy()
    return pasta

async def processo_principal():
    pasta_raiz = selecionar_pasta()
    if not pasta_raiz: return

    # 1. Estrutura de Pastas (Organização Total)
    pastas = {
        "origem": os.path.join(pasta_raiz, "Concluidos"),
        "txt": os.path.join(pasta_raiz, "Textos_TXT"),
        "voz": os.path.join(pasta_raiz, "Audios_Voz_PT"),
        "dub": os.path.join(pasta_raiz, "Videos_Dublados"),
        "temp": os.path.join(pasta_raiz, "temp_segments")
    }
    for p in pastas.values():
        if not os.path.exists(p): os.makedirs(p)

    print("-" * 50)
    print("INICIANDO DUBLAGEM SINCRONIZADA PROFISSIONAL")
    print("-" * 50)
    
    model = whisper.load_model("small", device="cpu")
    arquivos = [f for f in os.listdir(pasta_raiz) if f.lower().endswith(('.mp4', '.mkv', '.avi', '.mov'))]
    
    for arquivo in arquivos:
        caminho_origem = os.path.join(pasta_raiz, arquivo)
        nome_sem_ext = os.path.splitext(arquivo)[0]
        ext = os.path.splitext(arquivo)[1]
        
        c_dublado = os.path.join(pastas["dub"], f"{nome_sem_ext}_dublado{ext}")
        c_voz_completa = os.path.join(pastas["voz"], f"{nome_sem_ext}_VOZ_COMPLETA.mp3")
        c_txt = os.path.join(pastas["txt"], f"{nome_sem_ext}.txt")

        print(f"\n>>> PROCESSANDO: {arquivo}")
        
        try:
            inicio_proc = time.time()
            
            # 2. Transcrição e Mapeamento Temporal
            print(">> Traduzindo e mapeando tempos...")
            resultado = model.transcribe(caminho_origem, language="pt")
            
            # Salva o TXT na pasta certa
            with open(c_txt, "w", encoding="utf-8") as f:
                f.write(resultado["text"].strip())

            # 3. Criação do Áudio Sincronizado (Respeito aos Silêncios)
            # Duração total baseada no último segmento
            duracao_total_ms = int(resultado['segments'][-1]['end'] * 1000) + 1000
            audio_final = AudioSegment.silent(duration=duracao_total_ms)

            print(f">> Gerando {len(resultado['segments'])} frases e respeitando timestamps...")
            for i, seg in enumerate(resultado['segments']):
                c_temp_audio = os.path.join(pastas["temp"], f"seg_{i}.mp3")
                await gerar_segmento_audio(seg['text'], c_temp_audio)
                
                # Carimba a voz na posição exata (Contexto Temporal)
                fala = AudioSegment.from_mp3(c_temp_audio)
                audio_final = audio_final.overlay(fala, position=int(seg['start'] * 1000))
                
                # Remove o pequeno arquivo temporário para não lotar o disco
                os.remove(c_temp_audio)
            
            # Exporta a voz completa para a pasta de VOZ
            audio_final.export(c_voz_completa, format="mp3")
            
            # 4. Mesclagem Final (Vídeo Dublado)
            print(">> Unindo áudio sincronizado ao vídeo...")
            comando = f'ffmpeg -y -i "{caminho_origem}" -i "{c_voz_completa}" -map 0:v:0 -map 1:a:0 -c:v copy -c:a aac -shortest "{c_dublado}"'
            subprocess.run(comando, shell=True, stdout=subprocess.DEVNULL, stderr=subprocess.STDOUT)

            # 5. Organização Final
            shutil.move(caminho_origem, os.path.join(pastas["origem"], arquivo))
            
            tempo_gasto = int(time.time() - inicio_proc)
            print(f"✓ SUCESSO! Processado em {tempo_gasto}s")
            
        except Exception as e:
            print(f"Erro em {arquivo}: {e}")

    # Limpa a pasta temporária de vez
    if os.path.exists(pastas["temp"]):
        shutil.rmtree(pastas["temp"])

if __name__ == "__main__":
    asyncio.run(processo_principal())