# Capturas y cierre de la práctica

1. Ejecuta `python run.py test`. Cuando aparezca `CORRECCION OK: Python, C++ y comparacion entre lenguajes.`, toma una captura de la terminal con el comando y el resultado. Guárdala temporalmente como `01-correccion.png`.
2. Ejecuta `python run.py bench --profile full`. Al finalizar, toma una captura con las últimas mediciones y el mensaje `FIN`, incluyendo la ruta de resultados. Guárdala como `02-mediciones.png`.
3. Dentro de la carpeta de resultados que imprimió el programa, abre `evidencias/` y coloca esas dos imágenes. Los nombres sin espacios facilitan las referencias del reporte.
4. Si aparece un fallo real de memoria o de recursos, captura la terminal y el mensaje completo como `03-fallo-recursos.png`. Si ocurre un timeout, nómbralo `03-timeout.png`: no lo presentes como falta de RAM. Los errores se guardan también en `raw.csv`; no provoques un fallo artificial.
5. Ejecuta `python run.py report resultados/NOMBRE-DE-TU-CORRIDA`. Se incorporan automáticamente las imágenes PNG, JPG o WEBP presentes en `evidencias/` de esa corrida.
6. Abre `REPORTE.md` con vista previa Markdown y verifica tablas, gráficas y capturas. Si indica resultados parciales, revisa qué casos faltan o fallaron; no lo declares completo.

Las capturas deben mostrar tu ejecución real. La práctica exige especialmente evidencia si se agotan los recursos; las capturas de corrección y finalización sirven como respaldo adicional.

Si necesitas registrar la salida de toda la sesión, PowerShell permite `Start-Transcript -Path ejecucion.txt` antes de los comandos y `Stop-Transcript` después. Mueve ese archivo a la carpeta de resultados correspondiente.
