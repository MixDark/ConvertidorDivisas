# Convertidor de divisas

Aplicación web para convertir entre más de 14 monedas internacionales con tasas de cambio actualizadas en tiempo real. Construida con Flask y una arquitectura limpia en capas.

![Python](https://img.shields.io/badge/Python-3.10%2B-blue?logo=python)
![Flask](https://img.shields.io/badge/Flask-3.x-black?logo=flask)
![OWASP](https://img.shields.io/badge/Seguridad-OWASP%20Top%2010-red)
![License](https://img.shields.io/badge/Licencia-MIT-green)

---

## Tabla de contenidos

- [Características](#características)
- [Tecnologías](#tecnologías)
- [Arquitectura](#arquitectura)
- [Instalación](#instalación)
- [Configuración](#configuración)
- [Ejecución](#ejecución)
- [Monedas soportadas](#monedas-soportadas)
- [API endpoints](#api-endpoints)
- [Estrategia de tasas de cambio](#estrategia-de-tasas-de-cambio)
- [Seguridad](#seguridad)
- [Estructura del proyecto](#estructura-del-proyecto)

---

## Características

- 💱 **Conversión entre 14+ monedas** — USD, EUR, GBP, COP, MXN, BRL, ARS, CLP, PEN, JPY, CAD, AUD, CHF, CNY
- 🔄 **Tasas en tiempo real** — fuentes gratuitas sin necesidad de API key obligatoria
- ⚡ **Caché inteligente** — respuestas rápidas con actualización cada 5 minutos
- 🎨 **Diseño moderno** — glassmorphism, modo oscuro/claro, animaciones fluidas
- 🔢 **Formato de miles automático** — mientras el usuario escribe (`1.500.000`)
- ↕️ **Botón de intercambio** — invierte el par de monedas y reutiliza el resultado
- 🔒 **Seguridad OWASP Top 10** — cabeceras HTTP de seguridad, validación de entrada
- 📱 **Diseño responsive** — funciona en móvil, tablet y escritorio

---

## Capturas de pantalla

<img width="669" height="739" alt="image" src="https://github.com/user-attachments/assets/b3aff11d-3b30-42f2-a050-ef957fcda477" />  

<img width="662" height="800" alt="image" src="https://github.com/user-attachments/assets/b253ce65-ce67-446c-82c4-41166fd85641" />

---

## Tecnologías

| Capa | Tecnología |
|---|---|
| Servidor web | [Waitress](https://docs.pylonsproject.org/projects/waitress/) (producción) |
| Framework backend | [Flask](https://flask.palletsprojects.com/) |
| HTTP cliente | [Requests](https://requests.readthedocs.io/) |
| Frontend | HTML5, CSS3 (Vanilla), JavaScript (ES2022+) |
| Tipografía | [Outfit](https://fonts.google.com/specimen/Outfit) (Google Fonts) |
| Iconos | [Font Awesome 6](https://fontawesome.com/) |
| Variables de entorno | [python-dotenv](https://pypi.org/project/python-dotenv/) |

---

## Arquitectura

El proyecto sigue una **arquitectura limpia en capas**:

```
┌─────────────────────────────────┐
│         Presentación            │
│  HTML · CSS · JavaScript        │
└────────────────┬────────────────┘
                 │ HTTP
┌────────────────▼────────────────┐
│         API (Flask)             │
│  app/api/routes.py              │
└────────────────┬────────────────┘
                 │
┌────────────────▼────────────────┐
│         Servicios               │
│  ExchangeRateService            │
│  (multi-fuente + caché)         │
└────────────────┬────────────────┘
                 │
┌────────────────▼────────────────┐
│         Dominio                 │
│  Conversion (lógica pura)       │
└─────────────────────────────────┘
```

---

## Instalación

### Requisitos previos

- Python 3.10 o superior
- pip

### Pasos

```bash
# 1. Clonar el repositorio
git clone https://github.com/tu-usuario/ConvertidorDivisas.git
cd ConvertidorDivisas

# 2. Crear y activar entorno virtual
python -m venv .venv

# Windows
.venv\Scripts\activate

# Linux / macOS
source .venv/bin/activate

# 3. Instalar dependencias
pip install -r requirements.txt
```

---

## Configuración

Crea un archivo `.env` en la raíz del proyecto:

```env
# Opcional: API key de apilayer para usar como fuente primaria de tasas
# Si no se configura, la app usa fuentes gratuitas automáticamente
TRM_API_KEY=tu_api_key_aqui
```

> **Nota:** La aplicación funciona **sin ninguna API key**. Las fuentes gratuitas
> ([Open Exchange Rates](https://open.er-api.com) y [Frankfurter](https://api.frankfurter.app))
> se usan como respaldo automático.

---

## Ejecución

```bash
python run.py
```

La aplicación se abre automáticamente en `http://localhost:5000`.

---

## Monedas soportadas

| Código | Moneda | Símbolo |
|--------|--------|---------|
| USD | Dólar estadounidense | $ |
| EUR | Euro | € |
| GBP | Libra esterlina | £ |
| COP | Peso colombiano | $ |
| MXN | Peso mexicano | $ |
| BRL | Real brasileño | R$ |
| ARS | Peso argentino | $ |
| CLP | Peso chileno | $ |
| PEN | Sol peruano | S/ |
| JPY | Yen japonés | ¥ |
| CAD | Dólar canadiense | CA$ |
| AUD | Dólar australiano | A$ |
| CHF | Franco suizo | Fr |
| CNY | Yuan chino | ¥ |

---

## API endpoints

### `GET /`

Sirve la interfaz principal.

---

### `GET /currencies`

Devuelve el catálogo de monedas soportadas.

**Respuesta:**
```json
{
  "USD": { "name": "Dólar estadounidense", "flag": "🇺🇸", "symbol": "$" },
  "COP": { "name": "Peso colombiano",       "flag": "🇨🇴", "symbol": "$" }
}
```

---

### `POST /convertir`

Realiza la conversión entre dos monedas.

**Cuerpo (JSON):**
```json
{
  "amount": 1500000,
  "from_currency": "COP",
  "to_currency": "USD"
}
```

**Respuesta exitosa (`200`):**
```json
{
  "amount": 1500000,
  "from_currency": "COP",
  "to_currency": "USD",
  "rate": 0.000271,
  "result": 406.5
}
```

**Respuesta de error (`400` / `503`):**
```json
{
  "error": "Descripción del error"
}
```

---

## Estrategia de tasas de cambio

El servicio `ExchangeRateService` consulta las fuentes en cascada:

```
1. API principal (apilayer)   ← solo si TRM_API_KEY está configurada y es válida
       ↓ falla / 401
2. Open Exchange Rates         ← gratuita, sin key, soporta todas las monedas
       ↓ falla
3. Frankfurter (BCE)           ← gratuita, sin key, ~30 monedas principales
       ↓ falla
4. Caché stale                 ← último valor exitoso guardado en memoria
       ↓ sin datos
5. Error 503 → mensaje al usuario
```

Las tasas se **cachean 5 minutos** en memoria. Si la API key devuelve `401`,
la fuente principal se desactiva automáticamente para el resto de la sesión sin
generar mensajes de advertencia repetidos.

---

## Seguridad

El middleware de cabeceras HTTP aplica las siguientes protecciones (OWASP Top 10):

| Cabecera | Valor | Protección |
|---|---|---|
| `X-Content-Type-Options` | `nosniff` | MIME sniffing |
| `X-Frame-Options` | `DENY` | Clickjacking |
| `X-XSS-Protection` | `1; mode=block` | XSS reflejado |
| `Content-Security-Policy` | política estricta | Inyección de recursos |
| `Referrer-Policy` | `no-referrer-when-downgrade` | Fuga de información |

Además:
- Tamaño máximo de petición: **2 MB**
- Validación de tipos y rangos en el backend
- Sin datos sensibles expuestos en el frontend

---

## Estructura del proyecto

```
ConvertidorDivisas/
├── .env                          # Variables de entorno (no se sube a Git)
├── .gitignore
├── README.md
├── CHANGELOG.md
├── requirements.txt
├── run.py                        # Punto de entrada (Waitress + abre navegador)
└── app/
    ├── __init__.py               # Configuración Flask + middleware de seguridad
    ├── api/
    │   └── routes.py             # Endpoints: /, /currencies, /convertir
    ├── domain/
    │   └── conversion.py         # Entidad de negocio: cálculo de conversión
    ├── services/
    │   ├── exchange_service.py   # Tasas multi-fuente con caché (nuevo)
    │   └── trm_service.py        # Servicio original COP→USD (legacy)
    ├── static/
    │   ├── style.css             # Estilos (design tokens, glassmorphism)
    │   └── app.js                # Lógica frontend (fetch, animaciones, formato)
    └── templates/
        └── index.html            # Plantilla principal
```

---

## Licencia

MIT © 2026 — Convertidor de divisas
