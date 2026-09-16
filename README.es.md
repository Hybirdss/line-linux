<img src="assets/banner.png" alt="Un simpático pingüino de Linux con un portátil verde y burbujas de chat" width="100%">

# LINE Linux

[日本語](README.md) · [한국어](README.ko.md) · [简体中文](README.zh.md) · **Español** · [English](README.en.md)

Instala el LINE oficial de Windows en Linux con un entorno Wine dedicado y un acceso directo en el menú de aplicaciones. El asistente y la documentación admiten japonés, coreano, chino simplificado, español e inglés.

**Proyecto independiente y no oficial.** Las aplicaciones se descargan de los servidores oficiales de LINE. Inicia sesión con tu propia cuenta dentro de LINE. Los idiomas de la interfaz dependen de la configuración oficial de LINE.

## Instalación

Requisitos: **Linux x86_64, Wine 11 o posterior y X11 o XWayland**. En Ubuntu/Debian, instala primero Wine 11 o posterior siguiendo la [guía de WineHQ](https://gitlab.winehq.org/wine/wine/-/wikis/Debian-Ubuntu).

```bash
git clone https://github.com/Hybirdss/line-linux.git
cd line-linux
./line-linux --lang es install
```

Ejecútalo sin `sudo`. El asistente pide confirmación antes de instalar paquetes del sistema. La configuración inicial también descarga archivos de compatibilidad directamente de Microsoft y crea un pequeño asistente local. Después, abre **LINE Linux** desde el menú y completa la autenticación por teléfono o QR.

Si el comando de terminal no está disponible, usa `~/.local/bin/line-linux`.

## Uso diario

```bash
line-linux                      # Abrir la aplicación
line-linux update               # Actualizar LINE oficial
line-linux doctor               # Comprobar la instalación
line-linux autostart on         # Iniciar al entrar en el escritorio
line-linux autostart off        # Desactivar el inicio automático
line-linux uninstall            # Quitar el lanzador y conservar datos
```

Elige el idioma con `--lang ja`, `ko`, `zh`, `es` o `en`. Detecta tu configuración regional y recuerda el idioma elegido durante la instalación. El README predeterminado está en japonés.

Usa `install --no-launch` para instalar sin abrir la aplicación o `install --yes` para aceptar los paquetes. Cierra LINE, incluido su icono de bandeja, antes de actualizar. Para actualizar el asistente, descarga el repositorio más reciente y vuelve a ejecutar `install`.

## Entrada e integración con el escritorio

- Configura primero la entrada japonesa, coreana o china en Fcitx5/IBus. Wine usa la conexión X11/XIM también bajo Wayland.
- El asistente configura las fuentes y la plataforma Windows Qt para LINE, sin cambiar la entrada del sistema.
- Para problemas del portapapeles, comprueba XWayland. Para iconos de bandeja ausentes, revisa la barra; algunos paneles necesitan `xembedsniproxy`.
- Si el mosaico de Hyprland recorta la ventana, configura como flotante la clase de ventana de `line.exe`.

## Archivos y solución de problemas

| Elemento | Ubicación predeterminada |
| --- | --- |
| Lanzador | `~/.local/bin/line-linux` |
| Datos de aplicación, inicio de sesión y chats | `~/.local/share/line-linux/wine` |
| Registros | `~/.local/state/line-linux` |
| Caché de descargas | `~/.cache/line-linux` |

Se respetan las variables XDG estándar; `XDG_BIN_HOME` puede cambiar el directorio del lanzador. `uninstall` conserva los datos de Wine. Bórralos manualmente solo para eliminar todo.

Empieza con `line-linux doctor`. Consulta `install.log` para errores de configuración y `run.log` para errores de inicio. Informa de tu distribución, versión de Wine y síntomas en [Issues](https://github.com/Hybirdss/line-linux/issues). Nunca incluyas contraseñas, códigos ni chats.

El repositorio contiene código fuente, no binarios de LINE o Microsoft. Los archivos de compatibilidad tienen hashes fijos y solo sirven para el entorno Wine dedicado de LINE.

**Verificado:** instalación nueva de LINE 26.4.2.3957, repetición de la configuración, apertura de la pantalla de acceso, visualización del coreano, configuración del inicio automático y conservación de datos al quitar el lanzador en Arch Linux / Wine 11.15 (2026-09-16). No se han verificado la autenticación de cuentas, los mensajes, los archivos adjuntos, las llamadas ni otras distribuciones. Las actualizaciones de LINE o Wine pueden afectar a la compatibilidad.

[MIT License](LICENSE) cubre el código del asistente. LINE es propietario de su aplicación y marcas. [LINE oficial](https://line.me/) · [WineHQ](https://www.winehq.org/download)
