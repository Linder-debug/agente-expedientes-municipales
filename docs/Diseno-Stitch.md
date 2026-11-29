---
name: "Agente de Expedientes — Design System"
description: "Sistema de diseño para una herramienta cívica moderna de gestión y desbloqueo de expedientes municipales, con fondo claro, azul profundo y acentos turquesa."
---

## Overview

**Agente de Expedientes** es una herramienta operativa de precisión para funcionarios de Gestión Documentaria, jefaturas municipales y ciudadanos que consultan el estado de sus trámites. Su personalidad visual es **serena, competente y transparente**: evita la saturación de los portales municipales tradicionales y prioriza la lectura rápida, la trazabilidad de decisiones y la claridad de estado.

El estilo combina **Minimalismo operativo** y **Moderno corporativo**: fondo claro y aireado, tarjetas limpias con jerarquía tipográfica nítida, azul profundo institucional para la estructura y acentos turquesa para acciones de progreso, verificación y contacto ciudadano. Cada estado se comunica simultáneamente mediante **color, icono y etiqueta textual** para garantizar accesibilidad y lectura inequívoca.

## Colors

La paleta parte de un azul profundo institucional (`#0F2D52`) para anclas de navegación, encabezados y acciones principales, equilibrado con un turquesa operativo (`#0E9F9A` / `#006A66`) para el agente, avances verificados y estados activos, sobre superficies claras neutras (`#FAF9FC` y `#FFFFFF`) con abundante aire.

- **Primary (`#001835` / `#0F2D52`):** Autoridad institucional, acciones primarias de aprobación y estructura de navegación.
- **Secondary / Turquoise (`#006A66` / `#0E9F9A`):** Presencia del agente, acciones de avance, vínculos activos y estados verificados.
- **Semantic Status Tokens:** `success`, `warning`, `error` e `info` con sus respectivos contenedores suaves (`*-container` y `on-*-container`) para representar bloqueos, esperas, devoluciones y avances verificados siempre acompañados de icono y texto.

```yaml
colors:
  accent: "#0E9F9A"
  success: "#166534"
  on-success: "#FFFFFF"
  success-container: "#DCFCE7"
  on-success-container: "#14532D"
  warning: "#92400E"
  on-warning: "#FFFFFF"
  warning-container: "#FEF3C7"
  on-warning-container: "#78350F"
  info: "#075985"
  on-info: "#FFFFFF"
  info-container: "#E0F2FE"
  on-info-container: "#0C4A6E"
  light:
    primary: "#001835"
    on-primary: "#FFFFFF"
    primary-container: "#0F2D52"
    on-primary-container: "#EBF1FF"
    secondary: "#006A66"
    on-secondary: "#FFFFFF"
    secondary-container: "#D9F7F5"
    on-secondary-container: "#003735"
    tertiary: "#4B2702"
    on-tertiary: "#FFFFFF"
    tertiary-container: "#FFEEE2"
    on-tertiary-container: "#4B2702"
    error: "#BA1A1A"
    on-error: "#FFFFFF"
    error-container: "#FFDAD6"
    on-error-container: "#93000A"
    background: "#F7F8FA"
    on-background: "#1A1C1E"
    surface: "#FAF9FC"
    surface-dim: "#DAD9DD"
    surface-bright: "#FFFFFF"
    surface-container-lowest: "#FFFFFF"
    surface-container-low: "#F4F3F7"
    surface-container: "#EFEDF1"
    surface-container-high: "#E9E7EB"
    surface-container-highest: "#E3E2E6"
    on-surface: "#1A1C1E"
    surface-variant: "#E0E2EB"
    on-surface-variant: "#43474E"
    outline: "#74777F"
    outline-variant: "#D4D7E0"
    inverse-surface: "#2F3033"
    inverse-on-surface: "#F1F0F4"
    inverse-primary: "#ADC8F5"
  dark:
    primary: "#ADC8F5"
    on-primary: "#143156"
    primary-container: "#0F2D52"
    on-primary-container: "#D5E3FF"
    secondary: "#63D8D3"
    on-secondary: "#003735"
    secondary-container: "#00504D"
    on-secondary-container: "#B0FFFA"
    tertiary: "#F6BA88"
    on-tertiary: "#4B2702"
    tertiary-container: "#663D16"
    on-tertiary-container: "#FFDCC1"
    error: "#FFB4AB"
    on-error: "#690005"
    error-container: "#93000A"
    on-error-container: "#FFDAD6"
    background: "#121316"
    on-background: "#E3E2E6"
    surface: "#121316"
    surface-dim: "#121316"
    surface-bright: "#38393C"
    surface-container-lowest: "#0D0E11"
    surface-container-low: "#1A1C1E"
    surface-container: "#1E2022"
    surface-container-high: "#292A2D"
    surface-container-highest: "#343538"
    on-surface: "#E3E2E6"
    surface-variant: "#43474E"
    on-surface-variant: "#C4C6CF"
    outline: "#8E9199"
    outline-variant: "#43474E"
    inverse-surface: "#E3E2E6"
    inverse-on-surface: "#2F3033"
    inverse-primary: "#455F87"
```

## Typography

La jerarquía tipográfica combina **Red Hat Display** para títulos y encabezados con carácter institucional moderno, **Commissioner** para lectura prolongada en tablas, líneas de tiempo y mensajes ciudadanos, y **Reddit Mono** para códigos de expediente (`GD-026`), versiones de normativa, folios y acuses de entrega.

```yaml
typography:
  display-md:
    fontFamily: "Red Hat Display"
    fontSize: 36px
    fontWeight: 700
    lineHeight: 44px
    letterSpacing: -0.5px
  display-md-mobile:
    fontFamily: "Red Hat Display"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 34px
    letterSpacing: -0.25px
  headline-lg:
    fontFamily: "Red Hat Display"
    fontSize: 28px
    fontWeight: 700
    lineHeight: 36px
    letterSpacing: -0.25px
  headline-md:
    fontFamily: "Red Hat Display"
    fontSize: 22px
    fontWeight: 600
    lineHeight: 28px
    letterSpacing: -0.15px
  title-lg:
    fontFamily: "Red Hat Display"
    fontSize: 18px
    fontWeight: 600
    lineHeight: 24px
    letterSpacing: 0px
  title-md:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 600
    lineHeight: 22px
    letterSpacing: 0px
  body-lg:
    fontFamily: "Commissioner"
    fontSize: 16px
    fontWeight: 400
    lineHeight: 24px
    letterSpacing: 0px
  body-md:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 400
    lineHeight: 21px
    letterSpacing: 0px
  body-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 400
    lineHeight: 18px
    letterSpacing: 0.1px
  label-lg:
    fontFamily: "Commissioner"
    fontSize: 14px
    fontWeight: 600
    lineHeight: 20px
    letterSpacing: 0.1px
  label-md:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 600
    lineHeight: 16px
    letterSpacing: 0.2px
  label-sm:
    fontFamily: "Commissioner"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0.25px
  mono-md:
    fontFamily: "Reddit Mono"
    fontSize: 13px
    fontWeight: 500
    lineHeight: 18px
    letterSpacing: 0px
  mono-sm:
    fontFamily: "Reddit Mono"
    fontSize: 12px
    fontWeight: 500
    lineHeight: 16px
    letterSpacing: 0px
```

## Layout & Spacing

El sistema utiliza una retícula fluida con ancho máximo cómodo en escritorio (`1440px`, contenido principal centrado o con barra lateral fija de navegación de `240px` y panel lateral de autorización de `380px` cuando corresponde) y columna única en móvil (`390px`) con márgenes generosos de `16px–24px`. La escala parte de un paso base de `4px` / `8px` para garantizar alineación entre tarjetas, filas de tabla y bloques de línea de tiempo.

```yaml
spacing:
  gutter-xs: 4px
  gutter-sm: 8px
  gutter-md: 16px
  gutter-lg: 24px
  gutter-xl: 32px
  section: 40px
  page-margin: 24px
```

## Elevation & Depth

Se emplea una estrategia de **capas tonales limpias con bordes sutiles** (`outline-variant` de 1px y `surface-container-lowest` sobre `background` `#F7F8FA`). Las tarjetas principales reposan sobre fondo blanco puro con borde tenue, evitando sombras pesadas o efectos de vidrio. Solo los paneles de acción críticos o menús desplegables utilizan una sombra ambiental muy difusa para separarse del plano operativo.

## Shapes

Esquinas suaves y modernas que transmiten orden sin rigidez burocrática: `8px` en botones e inputs, `12px` en tarjetas internas y paneles, `16px` en contenedores principales y `9999px` en insignias de estado y filtros tipo píldora.

```yaml
rounded:
  sm: 6px
  DEFAULT: 8px
  md: 12px
  lg: 16px
  xl: 24px
  full: 9999px
```

## Motion & Micro-interaction

El movimiento es sobrio, rápido y funcional. Las transiciones de estado en botones, pestañas y filtros responden de forma inmediata (`120ms`), mientras que la apertura de cláusulas citadas o paneles de detalle se desacelera suavemente (`220ms`). Nada gira ni parpadea de forma decorativa.

```yaml
motion:
  state-change:
    duration: 120ms
    delay: 0ms
    timingFunction: ease-out
  surface-enter:
    duration: 220ms
    delay: 0ms
    timingFunction: cubic-bezier(0.2, 0, 0, 1)
  surface-exit:
    duration: 150ms
    delay: 0ms
    timingFunction: cubic-bezier(0.3, 0, 1, 1)
```

## Voice & Content Strategy

- **Tono:** Claro, respetuoso, directo y verificable. En escritorio usa terminología administrativa precisa; en la vista ciudadana traduce cada situación a lenguaje cotidiano sin tecnicismos ni notas internas.
- **Capitalización:** Tipo oración (*sentence case*) en títulos, botones, pestañas y etiquetas.
- **Etiquetas de acción:** Verbos orientados a resultado (`Aprobar y enviar`, `Devolver con motivo`, `Subir plano corregido`).
- **Estados:** Siempre combinan icono + texto explícito + color semántico (`En espera ciudadana`, `Bloqueo normativo`, `Avance verificado`).
- **Entorno de demostración:** Toda pantalla incluye de forma discreta pero visible la insignia **"Entorno ficticio"** para dejar claro que se trata de una demostración con datos simulados.

## Components

Component implementations live as individual HTML sticker sheet files in
`components/`. Each file contains the canonical, styled HTML components with
`<!-- COMPONENT: name -->` comment markers. Read each file before use.

- **Badge** → `@components/badge.html` — `badge-numeric`, `badge-dot`
- **Button** → `@components/button.html` — `button-primary`, `button-icon`, `button-with-icon`
- **Card** → `@components/card.html` — `card-elevated`, `card-action`, `card-interactive`, `card-interactive-2`
- **Table** → `@components/table.html` — `table-standard`, `table-interactive`, `table-selectable`
- **Tabs** → `@components/tabs.html` — `tabs-horizontal`, `tabs-with-icon`
