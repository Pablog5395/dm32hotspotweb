# Análisis técnico — DM32 Hotspot Web

Fecha: 10 de diciembre de 2026. Alcance de la revisión: archivos presentes en el directorio de trabajo; no se modificaron los árboles `OpenDMR-*` ni `MMDVMHost/`.

## 1. Cómo funciona el hotspot DM-32UV

El manual incluido en `OpenDMR-develop/docs/manual.md`, sección “DMR hotspot (MMDVM)”, indica que se selecciona **General options → Hotspot → MMDVM**, se conecta el cable de programación y se ejecuta MMDVMHost en el computador. Al recibir tramas MMDVM, el equipo entra a la pantalla de hotspot. Opera en simplex (DMO); frecuencia, color code y potencia los establece el host. El firmware sale del modo hotspot tras 20 s sin actividad del host.

El firmware incluido implementa el lado módem MMDVM en `src/services/hotspot.c`. Usa la radio HR_C7000 para sintonizar, recibir y transmitir. El buffer de radio es compartido entre recepción y transmisión, por lo que este modo es simplex. Esto no es un control remoto del CPS: la aplicación configura el host y el firmware ya instalado.

## 2. Comunicación con MMDVMHost

`src/services/hotspot.h` documenta el cable de programación a **115200 bit/s, 8N1**. No es Web Serial ni una API de configuración del radio. El host es el único proceso que debe abrir el dispositivo durante el uso.

En `hotspot.c`, el firmware consume tramas delimitadas por `0xE0`, longitud y comando, incluyendo `GET_VERSION (0x00)`, `GET_STATUS (0x01)`, `SET_CONFIG (0x02)`, `SET_MODE (0x03)`, `SET_FREQ (0x04)`, comandos DMR y respuestas `ACK (0x70)` / `NAK (0x7F)`. Reensambla tramas por UART0 desde el cable; no hay una API documentada para que un segundo proceso sondee el radio. El firmware informa `OpenGD77_HS v0.1.18 (Radio:DM-32, Mode:...)` como versión del módem.

## 3. Parámetros bajo control de MMDVMHost

El firmware acepta desde el host la frecuencia RX/TX, color code y nivel de potencia. La configuración del propio host contiene además identidad (callsign e ID), timeout, puerto/velocidad UART, servicios DMR y opciones de red. Estas opciones del host no se deben confundir con parámetros programables del radio. El manual del firmware especifica que el codeplug y el firmware no son administrados por el hotspot.

La telemetría que el firmware muestra incluye estado, frecuencia, color code, potencia, fuente/destino de llamada y, según el controlador de pantalla del host, dirección IP. No se encontró una API separada de lecturas RSSI/calibración disponible para el administrador web.

## 4. Compatibilidad verificada y límites de versión

El árbol `MMDVMHost/` local se identifica como `v1.0-282-gb5dc6af-dirty` (el sufijo indica cambios locales). `MMDVMHost/Conf.cpp` y `ModemPort.cpp` confirman soporte del protocolo UART, `UARTPort`, `UARTSpeed`, y la velocidad inicial 115200. La configuración de módem usa las claves `RXFrequency`, `TXFrequency`, `TXInvert`, `RXInvert`, `PTTInvert`, `TXDelay`, offsets y niveles. El ejemplo `MMDVM-dm32.ini` está presente, pero no se toma como configuración segura de salida.

No se encontró una declaración de matriz de versiones certificadas entre este firmware y MMDVMHost. La compatibilidad funcional está respaldada por el manual y el protocolo implementado, no por una garantía de versiones. El diagnóstico debe probar el proceso y dejar que el intercambio real confirme el módem. La aplicación no debe declarar el radio conectado por la mera presencia del puerto.

## 5. INI de red y BrandMeister

La configuración activa se interpreta por `MMDVMHost/Conf.cpp`. Para `[DMR Network]`, este árbol reconoce `Enable`, `GatewayAddress`, `GatewayPort`, `LocalAddress`, `LocalPort`, `Jitter`, `Slot1`, `Slot2`, `ModeHang` y `Debug`. No reconoce `Address`, `Port` ni un `Password` de red en esa sección. `Password` solo se reconoce en `[MQTT]` en este código.

El ejemplo local `MMDVM-dm32.ini` contiene claves adicionales `Address`, `Port` y `Password`; no coinciden con el parser verificado de este mismo árbol. Por tanto, la interfaz no las presentará como compatibles con este ejecutable. Una conexión BrandMeister autenticada puede requerir DMRGateway o una compilación/fork que implemente sus propias claves; debe configurarse según la documentación del componente instalado. No se generarán claves de BrandMeister adivinadas ni se copiará una contraseña del ejemplo local.

## 6. Serie, registros y limitaciones

Linux puede enumerar puertos y metadatos USB por sysfs / udev. Esa enumeración no verifica el protocolo MMDVM. El propietario del puerto durante operación será el proceso MMDVMHost. Para evitar interferencias, el administrador solo enumera, comprueba existencia/permisos y detecta ocupación sin abrir el puerto mientras el host esté activo.

MMDVMHost escribe eventos a stdout/stderr (o según su sección `[Log]`, a otros destinos); la aplicación captura ambos cuando ella inicia el proceso. El firmware entrega llamadas a la pantalla y el host puede registrar actividad, pero no se garantiza que cada versión exponga los mismos mensajes. Los nombres de fuente/destino se obtienen del texto de log, si existe, no de leer el flujo serie en paralelo.

Sin radio conectado no se pueden confirmar la negociación real, frecuencias en pantalla, transmisión/recepción, control de PTT, niveles RF ni comportamiento de timeout. La simulación de la aplicación no transmite RF.

## 7. Arquitectura propuesta

- Backend local Python: API HTTP en `127.0.0.1`, administrador de MMDVMHost con `subprocess.Popen` y argumentos separados (sin shell), enumeración pasiva de dispositivos, configuración INI compatible con el parser detectado, copias de seguridad, perfiles y log redactado.
- Interfaz web estática en español servida por el backend. La superficie de red queda en localhost; no se necesita un servicio externo. Los registros en vivo se emiten por eventos del servidor (SSE) desde el backend local. SSE es un flujo unidireccional adecuado para logs; el control del host usa solicitudes HTTP locales.
- Modo simulado separado del proceso físico: estados, validación y gestión de perfiles, sin abrir un puerto ni iniciar un transmisor.
- Los secretos se guardan en un archivo local con permisos restrictivos, nunca en logs ni ejemplos versionados. Antes de reemplazar un INI existente se crea copia de seguridad.

La primera versión no deberá afirmar compatibilidad con DMRGateway ni administrar el servicio de sistema externo. Si hay otro MMDVMHost activo, debe bloquear el inicio propio y explicar el conflicto.

## Fuentes del entorno

- `OpenDMR-develop/docs/manual.md`, apartados DMR hotspot y limitaciones.
- `OpenDMR-develop/src/services/hotspot.h` y `hotspot.c`.
- `OpenDMR-develop/src/services/cable_link.c`.
- `MMDVMHost/Conf.cpp`, `ModemPort.cpp`, `DMRNetwork.cpp` y `MMDVM-dm32.ini`.
