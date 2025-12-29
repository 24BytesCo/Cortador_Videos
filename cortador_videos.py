# -*- coding: utf-8 -*-
import os
from datetime import timedelta

from moviepy import VideoFileClip


def normalizar_ruta(ruta: str) -> str:
    """Limpia comillas y normaliza separadores para Windows."""
    ruta = ruta.strip()
    if (ruta.startswith('"') and ruta.endswith('"')) or (ruta.startswith("'") and ruta.endswith("'")):
        ruta = ruta[1:-1]
    return os.path.normpath(ruta)


def dividir_video(ruta_video, duracion_minutos_por_segmento):
    """Divide un video en segmentos de una duración específica."""
    if not os.path.exists(ruta_video):
        print(f"Error: El archivo '{ruta_video}' no se encontró.")
        return

    try:
        clip = VideoFileClip(ruta_video)
        duracion_total = clip.duration  # Duración en segundos

        duracion_segundos_por_segmento = duracion_minutos_por_segmento * 60

        num_segmentos = int(duracion_total // duracion_segundos_por_segmento)
        duracion_ultimo_segmento = duracion_total % duracion_segundos_por_segmento

        nombre_base = os.path.splitext(os.path.basename(ruta_video))[0]
        carpeta_base = os.path.dirname(os.path.abspath(ruta_video))
        directorio_salida = os.path.join(carpeta_base, "videos_cortados_adm", nombre_base)
        os.makedirs(directorio_salida, exist_ok=True)

        print("\n--- Preparando División ---")
        print(f"Duración total: {timedelta(seconds=duracion_total)}")
        print(f"Duración por segmento: {duracion_minutos_por_segmento} minutos")
        print(f"Guardando en: {directorio_salida}")

        # 1. Exportar segmentos completos
        for i in range(num_segmentos):
            inicio = i * duracion_segundos_por_segmento
            fin = inicio + duracion_segundos_por_segmento

            segmento = clip.subclipped(inicio, fin)

            nombre_archivo = os.path.join(
                directorio_salida,
                f"{i+1}.0 {nombre_base}_parte_{i+1}_de_{num_segmentos + (1 if duracion_ultimo_segmento > 0 else 0)}.mp4",
            )
            print(
                f"Exportando segmento {i+1} (Inicio: {timedelta(seconds=inicio)} - "
                f"Fin: {timedelta(seconds=fin)}) a {nombre_archivo}..."
            )

            segmento.write_videofile(
                nombre_archivo,
                codec="libx264",  # Codec estándar para MP4
                audio_codec="aac",
                temp_audiofile="temp-audio.m4a",  # Fix para problemas de audio en Windows
                remove_temp=True,
                logger=None,
            )

        # 2. Exportar el último segmento (si existe)
        if duracion_ultimo_segmento > 0:
            inicio_ultimo = num_segmentos * duracion_segundos_por_segmento
            fin_ultimo = duracion_total

            segmento_final = clip.subclipped(inicio_ultimo, fin_ultimo)

            nombre_archivo = os.path.join(
                directorio_salida, f"{num_segmentos+1}.0 {nombre_base}_parte_{num_segmentos+1}_de_{num_segmentos+1}.mp4"
            )
            print(
                f"Exportando segmento final (Inicio: {timedelta(seconds=inicio_ultimo)} - "
                f"Fin: {timedelta(seconds=fin_ultimo)}) a {nombre_archivo}..."
            )

            segmento_final.write_videofile(
                nombre_archivo,
                codec="libx264",
                audio_codec="aac",
                temp_audiofile="temp-audio.m4a",
                remove_temp=True,
                logger=None,
            )
            print(f"División completada. {num_segmentos + 1} videos creados en la carpeta '{directorio_salida}'.")
        else:
            print(f"División completada. {num_segmentos} videos creados en la carpeta '{directorio_salida}'.")

    except Exception as e:
        print(f"Ocurrió un error durante el procesamiento: {e}")
    finally:
        if "clip" in locals():
            clip.close()


if __name__ == "__main__":
    while True:
        ruta_video_input = input("Introduce la ruta completa del archivo de video (ej: C:/Users/yo/video.mp4): ")
        ruta_video = normalizar_ruta(ruta_video_input)
        if os.path.exists(ruta_video):
            break
        else:
            print(f"Ruta de archivo no válida o archivo no encontrado. Inténtalo de nuevo. Ruta leída: {ruta_video}")

    while True:
        try:
            duracion_minutos = float(input("¿Cada cuántos minutos desea obtener los segmentos de video? (ej: 5): "))
            if duracion_minutos > 0:
                break
            else:
                print("Por favor, introduce un número positivo.")
        except ValueError:
            print("Entrada no válida. Por favor, introduce un número (entero o decimal).")

    dividir_video(ruta_video, duracion_minutos)
