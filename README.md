# frametune

Hardware-aware PC gaming optimization platform with modular architecture,
Pydantic contracts, RAG guidance, dry-run validation, and snapshot records.

## Alcance real (importante)

`frametune` **no modifica archivos del sistema, drivers, registro ni configuración de juegos**.
Todo lo que hace es:

- Leer datos del equipo (`/proc`, `nvidia-smi`) y devolver un snap de hardware.
- Recuperar consejos de `rag_engine/knowledge/hardware_rules.json`.
- Evaluar una propuesta en modo **dry-run** (`/dry-run`): ajusta o bloquea valores
  según guardrails y guarda un **registro JSON** en `snapshots/` (ignorado por git).
  Los `rollback_steps` son instrucciones orientativas; todavía no existe un
  mecanismo automático de restauración, porque ningún ajuste se aplica al equipo.

Las cifras de VRAM y de FPS de la sección 4 de la interfaz son una **heurística
orientativa de demostración**, no una medición real de consumo ni de rendimiento.

## Arranque

Requiere Python 3.11+ en WSL2/Linux (o un entorno equivalente):

```bash
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python -m uvicorn api.main:app --port 8000
```

Ese comando se ejecuta **desde la raíz del repositorio** y deja la web en
`http://127.0.0.1:8000/` (y Swagger en `http://127.0.0.1:8000/docs`).
Durante el desarrollo puedes añadir `--reload` para recargar cambios automáticamente.

```bash
pytest -v
```

## Detección de GPU en WSL2 / Linux

La detección de gráfica se apoya exclusivamente en `nvidia-smi`
(`agent/hardware.py`), con un timeout de 3 s:

- Solo ve GPUs **NVIDIA** con el driver expuesto al entorno (típicamente WSL2 con
  soporte CUDA/NVIDIA instalado). AMD, Intel y Apple se reportan como
  «No detectada»; tampoco se detecta VRAM si `nvidia-smi` no informa `memory.total`.
- Cuando no hay VRAM conocida, la interfaz lo indica explícitamente: **no asume
  un límite de 2048 MB** y marca la estimación como orientativa.
- Los avisos de WSL2 recuerdan que los ajustes gráficos se simulan y que el
  resultado final debe comprobarse en Windows.
