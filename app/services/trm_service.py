import requests
import logging
import time
from requests import HTTPError

logger = logging.getLogger(__name__)

# ─── Fuentes gratuitas de respaldo (sin API key) ──────────────────────────────
# Devuelven COP por 1 USD → eso es la TRM
_FALLBACK_SOURCES = [
    {
        "name": "Open Exchange Rates (free)",
        "url":  "https://open.er-api.com/v6/latest/USD",
        "parse": lambda d: d["rates"]["COP"],
    },
    {
        "name": "Frankfurter (BCE)",
        "url":  "https://api.frankfurter.app/latest?from=USD&to=COP",
        "parse": lambda d: d["rates"]["COP"],
    },
]


class TRMService:
    """
    Obtiene la TRM (COP por 1 USD) con estrategia de múltiples fuentes:
      1. API principal configurada (apilayer u otra con key)
      2. Fuentes gratuitas públicas en orden de prioridad
      3. Último valor exitoso cacheado en memoria
    """

    def __init__(self, api_url: str, cache_seconds: int = 300):
        self.api_url          = api_url
        self.cache_seconds    = cache_seconds          # 5 min por defecto
        self._cached_trm      = None                   # último valor conocido
        self._cache_ts        = 0.0                    # cuando se guardó
        self._primary_disabled = not api_url           # deshabilitar si no hay URL

    # ── Cache ─────────────────────────────────────────────────────────────────
    def _cache_valid(self) -> bool:
        return (
            self._cached_trm is not None
            and (time.monotonic() - self._cache_ts) < self.cache_seconds
        )

    def _save_cache(self, trm: float):
        self._cached_trm = trm
        self._cache_ts   = time.monotonic()
        logger.info("TRM actualizada en caché: %.2f COP/USD", trm)

    # ── Fuente principal (apilayer) ───────────────────────────────────────────
    def _from_primary(self) -> float | None:
        if self._primary_disabled:
            return None
        try:
            r = requests.get(self.api_url, timeout=5)
            r.raise_for_status()
            data = r.json()

            # apilayer devuelve: {"rates": {"USD": 0.000248...}, "base": "COP"}
            # → 1 USD = 1 / rates["USD"]  COP
            if "rates" in data and "USD" in data.get("rates", {}):
                return round(1 / data["rates"]["USD"], 2)

            # Algunos endpoints devuelven directamente "trm"
            if "trm" in data:
                return float(data["trm"])

        except HTTPError as e:
            if e.response is not None and e.response.status_code == 401:
                # API key inválida o sin permisos: deshabilitar para esta sesión
                self._primary_disabled = True
                logger.info(
                    "API principal desactivada (clave inválida o sin permisos). "
                    "Usando fuentes gratuitas de respaldo."
                )
            else:
                logger.warning("Fuente principal falló: %s", e)
        except Exception as e:
            logger.warning("Fuente principal falló: %s", e)
        return None

    # ── Fuentes gratuitas de respaldo ─────────────────────────────────────────
    def _from_fallbacks(self) -> float | None:
        for source in _FALLBACK_SOURCES:
            try:
                r = requests.get(source["url"], timeout=5)
                r.raise_for_status()
                trm = round(float(source["parse"](r.json())), 2)
                logger.info("TRM obtenida de '%s': %.2f", source["name"], trm)
                return trm
            except Exception as e:
                logger.warning("Fuente '%s' falló: %s", source["name"], e)
        return None

    # ── Punto de entrada público ──────────────────────────────────────────────
    def obtener_trm(self) -> float:
        # 1. Devolver caché si aún es válida
        if self._cache_valid():
            return self._cached_trm

        # 2. Intentar fuente principal
        trm = self._from_primary()

        # 3. Intentar fuentes gratuitas
        if trm is None:
            trm = self._from_fallbacks()

        # 4. Usar último valor conocido si todo falló
        if trm is None and self._cached_trm is not None:
            logger.error("Todas las fuentes fallaron; usando último valor cacheado: %.2f", self._cached_trm)
            return self._cached_trm

        # 5. Sin datos → lanzar excepción para que el API lo informe al cliente
        if trm is None:
            raise RuntimeError("No se pudo obtener la TRM desde ninguna fuente.")

        self._save_cache(trm)
        return trm
