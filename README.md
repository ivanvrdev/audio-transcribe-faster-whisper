# audio/transcribe faster-whisper

## Cómo ejecutar? (Desarrollo)

1. Clona el repositorio
2. Ejecuta la PowerShell como admin
3. Crea un entorno virtual
```PowerShell
python -m venv venv
```
4. Activa el entorno virtual
```PowerShell
.\venv\Scripts\Activate
```
5. Instala las dependencias del archivo .\requirements.txt
```PowerShell
pip install -r requirements.txt
```
6. Ejecutar el servidor
```PowerShell
uvicorn main:app --host 0.0.0.0 --port 8000
```

## Próximanente Dockerfile ;)

