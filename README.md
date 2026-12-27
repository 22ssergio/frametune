# frametune

Herramienta en Python para revisar tu PC, ver consejos y probar ajustes de juegos **sin cambiar nada en el sistema**.

## Qué hace (y qué no)
- Lee datos básicos del equipo (`/proc`) y, si hay GPU NVIDIA con `nvidia-smi`, su VRAM (con timeout de 3 s en `agent/hardware.py`).
- Recupera guías de `rag_engine/knowledge/hardware_rules.json` y simula propuestas en modo prueba (*dry-run*), guardando un registro JSON en `snapshots/` (ignorado por Git).
- **No modifica** Windows, drivers, registro ni archivos de juegos. Los `rollback_steps` y las estimaciones de FPS/VRAM son orientativos.

## Qué necesitas antes
- **Git** y **Python 3.11+** en **WSL2 o Linux** (o entorno equivalente).
- Acceso a internet para clonar el repositorio e instalar dependencias.
- Opcional: drivers NVIDIA con `nvidia-smi` expuesto al entorno (en AMD, Intel, Mac o sin ese comando se marca como no detectada o sin VRAM conocida).

## Paso a paso para instalar y usar

1. Clona el repositorio y entra en la carpeta:
   `git clone https://github.com/22ssergio/frametune.git`
   `cd frametune`

2. Crea y activa el entorno virtual:
   `python3 -m venv .venv`
   `source .venv/bin/activate`

3. Instala las dependencias necesarias (asegúrate de tener `pip` actualizado si hace falta):
   `python -m pip install --upgrade pip`
   `pip install -r requirements.txt`

4. Comprueba que los tests pasan:
   `pytest -v`

5. Arranca el servidor local:
   `python -m uvicorn api.main:app --port 8000`
   (Durante el desarrollo puedes añadir `--reload`.)

6. Abre en el navegador:
   - Interfaz web: `http://localhost:8000/`
   - Documentación Swagger: `http://localhost:8000/docs`

## Consejos rápidos
- Para abrirlo desde otro equipo de tu red local, añade `--host 0.0.0.0` al comando de `uvicorn`.
- En Python 3.14, `pytest -v` puede mostrar un `StarletteDeprecationWarning` relacionado con `httpx`; no bloquea la ejecución ni el uso del proyecto.
