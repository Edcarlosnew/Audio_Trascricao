import whisper
import os
import time
import shutil
import tkinter as tk
from tkinter import filedialog
import torch # Adicionado para detecção de GPU

def formatar_tempo(segundos):
    horas = int(segundos // 3600)
    minutos = int((segundos % 3600) // 60)
    segs = int(segundos % 60)
    return f"{horas:02d}:{minutos:02d}:{segs:02d}"

def selecionar_pasta():
    root = tk.Tk()
    root.withdraw()
    root.attributes('-topmost', True)
    pasta = filedialog.askdirectory(title='Selecione a pasta com Vídeos ou Áudios')
    root.destroy()
    return pasta

def executar():
    # 1. Configuração de Hardware (Melhoria de performance)
    device = "cuda" if torch.cuda.is_available() else "cpu"
    
    # 2. Seleção da Pasta
    pasta_origem = selecionar_pasta()
    
    if not pasta_origem:
        print("Nenhuma pasta selecionada. Encerrando...")
        return

    pasta_concluidos = os.path.join(pasta_origem, "Concluidos")
    if not os.path.exists(pasta_concluidos):
        os.makedirs(pasta_concluidos)

    print("-" * 50)
    print(f"PASTA: {pasta_origem}")
    print(f"HARDWARE: {device.upper()} | MODELO: Medium")
    print("-" * 50)
    
    # 3. Carregar o Modelo
    print("Carregando cérebro da IA... Aguarde.")
    model = whisper.load_model("medium", device=device)

    # 4. Listar Arquivos (Adicionado MP3, WAV, M4A e FLAC)
    extensoes = ('.mp4', '.mkv', '.avi', '.mov', '.flv', '.mp3', '.wav', '.m4a', '.flac')
    arquivos = [f for f in os.listdir(pasta_origem) if f.lower().endswith(extensoes)]
    
    if not arquivos:
        print(f"ERRO: Nenhum arquivo compatível encontrado!")
        return

    print(f"Encontrados {len(arquivos)} arquivos para processar.\n")

    for arquivo in arquivos:
        caminho_v = os.path.join(pasta_origem, arquivo)
        # Usamos splitext para remover a extensão original corretamente
        nome_puro = os.path.splitext(arquivo)[0]
        caminho_saida_base = os.path.join(pasta_origem, nome_puro)
        
        print(f"\n>>> PROCESSANDO: {arquivo}")
        
        try:
            inicio = time.time()
            # O Whisper detecta automaticamente se é áudio ou vídeo
            resultado = model.transcribe(caminho_v, language="pt", verbose=False)
            
            # Salva Texto Limpo
            with open(f"{caminho_saida_base}.txt", "w", encoding="utf-8") as f:
                f.write(resultado["text"].strip())
            
            # Salva Texto com Marcadores de Tempo
            with open(f"{caminho_saida_base}_tempo.txt", "w", encoding="utf-8") as f:
                for seg in resultado['segments']:
                    t = f"[{formatar_tempo(seg['start'])} -> {formatar_tempo(seg['end'])}]"
                    f.write(f"{t} {seg['text'].strip()}\n")
            
            print(f"✓ Concluído em {int(time.time() - inicio)} segundos")
            
            # Move o arquivo original para Concluidos
            shutil.move(caminho_v, os.path.join(pasta_concluidos, arquivo))
            
        except Exception as e:
            print(f"Erro ao processar {arquivo}: {e}")

    print("\n" + "="*50)
    print("TODOS OS ARQUIVOS FORAM PROCESSADOS!")
    print("="*50)

if __name__ == "__main__":
    executar()