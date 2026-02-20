# Changelog

Todos los cambios notables de este proyecto se documentan en este archivo.

El formato sigue [Keep a Changelog](https://keepachangelog.com/es/1.0.0/),
y el proyecto usa [Versionado Semántico](https://semver.org/lang/es/).

---

## [1.0.0] — 2026-02-20

### Añadido

- **Soporte multi-moneda** — conversión entre 14 monedas internacionales:
  USD, EUR, GBP, COP, MXN, BRL, ARS, CLP, PEN, JPY, CAD, AUD, CHF, CNY.
- **Servicio `ExchangeRateService`** con estrategia de múltiples fuentes en cascada:
  1. API principal (apilayer, si hay clave válida en `.env`)
  2. Open Exchange Rates (gratuita, sin API key)
  3. Frankfurter / BCE (gratuita, sin API key)
  4. Caché stale como último recurso
- **Caché en memoria** de 5 minutos por moneda base para evitar peticiones redundantes.
- **Auto-desactivación de API key inválida** — si la fuente principal devuelve `401`, se deshabilita silenciosamente para el resto de la sesión.
- **Endpoint `GET /currencies`** — devuelve el catálogo de monedas al frontend.
- **Endpoint `POST /convertir`** — acepta `amount`, `from_currency` y `to_currency`.
- **Endpoint `GET /`** — sirve la interfaz principal.
- **Botón de intercambio** (⇅) — invierte el par y reutiliza el resultado anterior como nuevo monto.
- **Separador de miles automático** mientras el usuario escribe (`1500000` → `1.500.000`).
- **Visualización de tasa inteligente** — cuando la tasa es < 1 se muestra la inversa (`1 USD = 3.676 COP`).
- **Diseño premium** — glassmorphism, orbes de aurora animados, gradientes, tipografía Outfit (Google Fonts).
- **Modo oscuro/claro** con persistencia en `localStorage` y detección de preferencia del sistema.
- **Animación count-up** en el resultado de la conversión.
- **CSS en archivo separado** (`app/static/style.css`) — separación de responsabilidades.
- **JavaScript modular** (`app/static/app.js`) — organizado por secciones con nomenclatura clara.
- **Cabeceras de seguridad HTTP** (OWASP Top 10): `X-Content-Type-Options`, `X-Frame-Options`, `X-XSS-Protection`, `Content-Security-Policy`, `Referrer-Policy`.
- **Validación de entrada** y tamaño máximo de petición (2 MB) en el backend.
- **Apertura automática del navegador** al ejecutar `run.py`.
- **Servidor de producción** con [Waitress](https://docs.pylonsproject.org/projects/waitress/).
- **Diseño responsivo** — compatible con móvil, tablet y escritorio.

---

[1.0.0]: https://github.com/tu-usuario/ConvertidorDivisas/releases/tag/v1.0.0
