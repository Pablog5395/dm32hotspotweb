# DM32 Hotspot Web

Administrador gráfico local para un DM-32UV con firmware OpenDMR y MMDVMHost. La interfaz y la documentación están en español. El código vive separado de los árboles originales del firmware y de MMDVMHost.

## Estado de esta versión

Incluye panel de estado, selección pasiva del puerto serie, configuración de estación/modem/DMR/red compatible con el parser MMDVMHost revisado, copia de seguridad INI, perfiles locales, importación/exportación, logs del proceso en tiempo real (SSE), diagnósticos y controles explícitos de inicio/detención. El modo simulado no abre el puerto ni inicia un transmisor.

No declara conexión con el radio ni con la red si no pudo comprobarse. La compatibilidad con DMRGateway, secretos BrandMeister y otras variantes de MMDVMHost todavía no está implementada; ver [análisis técnico](docs/ANALISIS_TECNICO.md). El usuario debe configurar y verificar su gateway según la versión instalada.

## Requisitos

- Linux (preparado para Fedora) y Python 3.10 o posterior.
- MMDVMHost instalado para operación real.
- Usuario con permisos sobre el dispositivo serie. No se necesitan permisos root para ejecutar la aplicación.

La aplicación usa la biblioteca estándar de Python y no necesita instalar paquetes ni descargar recursos. No requiere npm, React ni servicios externos para su uso habitual.

## Instalar y ejecutar

```sh
cd /home/leandro/OPENDMR/dm32-hotspot-web
./install.sh
./run.sh
```

Abrir <http://127.0.0.1:8765>. El servicio escucha solo en loopback. Detenerlo con Ctrl+C en la ventana que lo ejecuta. El proceso MMDVMHost iniciado por la aplicación se detiene al salir.

## Primera configuración

1. En el DM-32UV seleccione **General options → Hotspot → MMDVM**.
2. Conecte el cable USB de programación.
3. En **Radio / USB**, busque y seleccione el puerto `ttyUSB…` o `ttyACM…`. La búsqueda no abre el dispositivo.
4. En **Estación y módem**, complete callsign, DMR ID, frecuencia y ruta absoluta del ejecutable MMDVMHost. RX y TX se mantienen en la misma frecuencia simplex.
5. En **DMR / Red**, ajuste el Color Code y los parámetros de red admitidos.
6. Guarde. Revise **Diagnóstico** y confirme el inicio en **Inicio**.
7. Use **Detener** para apagar MMDVMHost cuando termine.

El ejemplo de MMDVMHost presente en el espacio de trabajo no se copia: contiene datos locales y emplea algunas claves de red no reconocidas por el parser encontrado. La contraseña de BrandMeister no se muestra, no se registra ni se almacena en esta versión. Para la conexión autenticada, prepare primero un DMRGateway compatible por separado; la integración de su servicio y archivo de configuración sigue pendiente.

## Archivos y seguridad

- Datos de usuario: `${XDG_CONFIG_HOME:-~/.config}/dm32-hotspot-web/`.
- Configuración actual y perfiles: permisos restringidos al usuario.
- Cada guardado reemplazando un INI crea un `.bak-AAAAmmdd-HHMMSS`.
- El servidor no escucha fuera de `127.0.0.1`; no ejecuta comandos proporcionados por el navegador y no utiliza shell.
- El inicio requiere confirmación visual. La aplicación no inicia sola ni genera transmisiones de prueba.
- No edita firmware ni codeplug.

## Simulación

```sh
./run.sh --simulate
```

Permite recorrer la interfaz, guardar ajustes y perfiles, validar campos y probar controles sin abrir un puerto ni ejecutar MMDVMHost. El estado simulado se muestra con una etiqueta propia.

## Desinstalar

Cierre la aplicación y elimine esta carpeta para quitar el programa. Para borrar también los perfiles y la configuración, elimine manualmente `${XDG_CONFIG_HOME:-~/.config}/dm32-hotspot-web/`. La desinstalación no toca firmware, codeplug, MMDVMHost del sistema ni sus archivos.

## Pruebas automatizadas

```sh
python3 -m unittest discover -s tests -v
```

Las pruebas cubren validación, conversiones de frecuencia, formato/capitalización INI, respaldos y redacción de secretos. No transmiten RF ni necesitan hardware.
