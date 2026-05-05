import yt_dlp
import os

def baixar_conteudo(url):
    # Opções de configuração
    ydl_opts = {
        # Formato: Melhor vídeo MP4 + Melhor áudio M4A = Resultado MP4 perfeito
        'format': 'bestvideo[ext=mp4]+bestaudio[ext=m4a]/best[ext=mp4]/best',
        
        # Template do nome do arquivo:
        # Se for playlist: "Nome da Playlist/01 - Titulo.mp4"
        # Se for vídeo único: "Titulo.mp4"
        'outtmpl': '%(playlist_title)s/%(playlist_index)s - %(title)s.%(ext)s' if 'list=' in url else '%(title)s.%(ext)s',
        
        'noplaylist': False, # Permite baixar playlists completas
        'quiet': False,      # Mostra o progresso no terminal
        'no_warnings': True,
    }

    try:
        with yt_dlp.YoutubeDL(ydl_opts) as ydl:
            print(f"--- Iniciando Processo ---")
            ydl.download([url])
            print(f"\n--- Tudo pronto! Verifique sua pasta. ---")
    except Exception as e:
        print(f"\n[ERRO]: Ocorreu um problema: {e}")

if __name__ == "__main__":
    print("--- AUTOMADOR DE DOWNLOADS (YT-DLP) ---")
    link = input("Cole o link (Vídeo ou Playlist): ").strip()
    
    if link:
        baixar_conteudo(link)
    else:
        print("Link inválido.")


       