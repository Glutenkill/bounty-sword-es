# Bounty Sword — Traducción al castellano

Traducción no oficial al castellano de **Bounty Sword** (Super Famicom, Pioneer LDC 1995).

- Traducción al español: **Glutenkill**
- Versión: **beta 4**
- Traducida directamente desde la ROM japonesa.


| | |
|---|---|
| ![Título](capturas/01-titulo.png) | ![Capítulo](capturas/02-capitulo.png) |
| ![Episodio](capturas/03-episodio.png) | ![Fecha](capturas/04-fecha.png) |

## Cómo aplicar el parche

1. Consigue tu propia copia del juego japonés: `Bounty Sword (Japan).sfc` (3 MB, sin cabecera).
2. Aplica `parche/Bounty Sword (ES) beta4.xdelta` (xdelta UI, Delta Patcher) o `parche/Bounty Sword (ES) beta4.ips` (Lunar IPS, Floating IPS).
3. La ROM resultante ocupa 4 MB; cárgala en el emulador o en tu consola.

Este repositorio no incluye ninguna ROM ni imagen del juego.

## Pendiente

- Rótulos gráficos LV/EX/HP/SP de la ficha.
- Textos de la intro animada y "PRESENTS" (gráficos).
- "Borrar" en la pantalla de archivos sale como "Bor." (solo caben 2 caracteres).
- Partida completa de prueba.

## Cambios

Ver [CAMBIOS.md](CAMBIOS.md).

## Estructura

- `traduccion/` — texto en castellano (guion `b00`–`b14`, menús, descripciones y objetos).
- `tools/` — herramientas de extracción, inserción, gráficos y creación del parche.
