#!/usr/bin/env python3
"""Cola a trilha nos vídeos animados já renderizados (sem recodificar o vídeo).

    python3 finalizar.py                        # respeita SELECAO
    python3 finalizar.py --formato reels|feed|ambos

Entrada:  reels-lila-pitanga-animado.mp4 / feed-lila-pitanga-animado.mp4
          audio/trilha-lila-pitanga.wav
Saída:    <formato>-lila-pitanga-com-trilha.mp4
"""
import argparse
import subprocess
from pathlib import Path

BASE = Path(__file__).parent
TRILHA = BASE / "audio" / "trilha-lila-pitanga.wav"

# Quem é gerado quando ninguém passa --formato: "ambos" | "reels" | "feed"
SELECAO = "ambos"

MUDO = {
    "reels": "reels-lila-pitanga-animado.mp4",
    "feed": "feed-lila-pitanga-animado.mp4",
}


def muxar(formato):
    origem = BASE / MUDO[formato]
    destino = BASE / f"{formato}-lila-pitanga-com-trilha.mp4"
    if not origem.exists():
        raise SystemExit(f"falta {origem.name} — rode build_video_anim.py antes")
    if not TRILHA.exists():
        raise SystemExit("falta audio/trilha-lila-pitanga.wav — rode build_trilha.py")

    cmd = [
        "ffmpeg", "-y", "-hide_banner", "-loglevel", "error",
        "-i", str(origem), "-i", str(TRILHA),
        "-c:v", "copy", "-c:a", "aac", "-b:a", "192k",
        "-shortest", "-movflags", "+faststart", str(destino),
    ]
    if subprocess.run(cmd).returncode != 0:
        raise SystemExit(f"ffmpeg falhou no mux de {formato}")
    print(f"[{formato}] {destino.name} {destino.stat().st_size/1024/1024:.2f} MB")


def main():
    ap = argparse.ArgumentParser(description="Cola a trilha nos vídeos")
    ap.add_argument("--formato", choices=["ambos", "reels", "feed"],
                    default=SELECAO, help="quais formatos finalizar (padrão: SELECAO)")
    args = ap.parse_args()

    ordem = ["reels", "feed"] if args.formato == "ambos" else [args.formato]
    print("formatos:", ", ".join(ordem))
    for fmt in ordem:
        muxar(fmt)


if __name__ == "__main__":
    main()
