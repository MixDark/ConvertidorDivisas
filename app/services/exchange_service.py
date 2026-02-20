import requests
import logging
import time
from requests import HTTPError

logger = logging.getLogger(__name__)

# ─── Catálogo de monedas soportadas ───────────────────────────────────────────
SUPPORTED_CURRENCIES = {
    'USD': {'name': 'Dólar estadounidense', 'flag': '🇺🇸', 'symbol': '$'},
    'EUR': {'name': 'Euro',                 'flag': '🇪🇺', 'symbol': '€'},
    'GBP': {'name': 'Libra esterlina',      'flag': '🇬🇧', 'symbol': '£'},
    'COP': {'name': 'Peso colombiano',      'flag': '🇨🇴', 'symbol': '$'},
    'MXN': {'name': 'Peso mexicano',        'flag': '🇲🇽', 'symbol': '$'},
    'BRL': {'name': 'Real brasileño',       'flag': '🇧🇷', 'symbol': 'R$'},
    'ARS': {'name': 'Peso argentino',       'flag': '🇦🇷', 'symbol': '$'},
    'CLP': {'name': 'Peso chileno',         'flag': '🇨🇱', 'symbol': '$'},
    'PEN': {'name': 'Sol peruano',          'flag': '🇵🇪', 'symbol': 'S/'},
    'JPY': {'name': 'Yen japonés',          'flag': '🇯🇵', 'symbol': '¥'},
    'CAD': {'name': 'Dólar canadiense',     'flag': '🇨🇦', 'symbol': 'CA$'},
    'AUD': {'name': 'Dólar australiano',    'flag': '🇦🇺', 'symbol': 'A$'},
    'CHF': {'name': 'Franco suizo',         'flag': '🇨🇭', 'symbol': 'Fr'},
    'CNY': {'name': 'Yuan chino',           'flag': '🇨🇳', 'symbol': '¥'},
}

_FREE_SOURCES = [
    {
        'name': 'Open Exchange Rates',
        'url':  'https://open.er-api.com/v6/latest/{base}',
        'parse': lambda d: d['rates'],
    },
    {
        'name': 'Frankfurter (BCE)',
        'url':  'https://api.frankfurter.app/latest?from={base}',
        'parse': lambda d: d['rates'],
    },
]


class ExchangeRateService:
    """
    Obtiene tasas de cambio entre cualquier par de monedas.

    Estrategia multi-fuente en cascada:
      1. API principal (apilayer, si hay key válida)
      2. Open Exchange Rates  (gratis, sin key)
      3. Frankfurter / BCE    (gratis, sin key)
      4. Caché stale          (último valor exitoso)
    """

    def __init__(self, primary_api_key: str = '', cache_seconds: int = 300):
        self.primary_api_key   = primary_api_key.strip()
        self.cache_seconds     = cache_seconds
        self._cache: dict      = {}          # base -> (rates_dict, timestamp)
        self._primary_disabled = not self.primary_api_key

    # ── Caché ──────────────────────────────────────────────────────────────────
    def _cache_get(self, base: str) -> dict | None:
        entry = self._cache.get(base)
        if entry and (time.monotonic() - entry[1]) < self.cache_seconds:
            return entry[0]
        return None

    def _cache_set(self, base: str, rates: dict):
        self._cache[base] = (rates, time.monotonic())
        logger.info("Tasas actualizadas en caché (base=%s).", base)

    # ── Fuente principal (apilayer) ────────────────────────────────────────────
    def _from_primary(self, base: str) -> dict | None:
        if self._primary_disabled:
            return None
        url = (
            f'https://api.apilayer.com/exchangerates_data/latest'
            f'?base={base}&apikey={self.primary_api_key}'
        )
        try:
            r = requests.get(url, timeout=5)
            r.raise_for_status()
            data = r.json()
            if 'rates' in data:
                return {k: float(v) for k, v in data['rates'].items()}
        except HTTPError as e:
            if e.response is not None and e.response.status_code == 401:
                self._primary_disabled = True
                logger.info(
                    "API principal desactivada (clave inválida). "
                    "Usando fuentes gratuitas de respaldo."
                )
            else:
                logger.warning("Fuente principal falló: %s", e)
        except Exception as e:
            logger.warning("Fuente principal falló: %s", e)
        return None

    # ── Fuentes gratuitas de respaldo ──────────────────────────────────────────
    def _from_free_sources(self, base: str) -> dict | None:
        for source in _FREE_SOURCES:
            url = source['url'].format(base=base)
            try:
                r = requests.get(url, timeout=5)
                r.raise_for_status()
                rates = {k: float(v) for k, v in source['parse'](r.json()).items()}
                logger.info("Tasas obtenidas de '%s' (base=%s).", source['name'], base)
                return rates
            except Exception as e:
                logger.warning("Fuente '%s' no disponible: %s", source['name'], e)
        return None

    # ── Obtener tasas para una moneda base ─────────────────────────────────────
    def _get_rates(self, base: str) -> dict:
        rates = self._cache_get(base)
        if rates:
            return rates

        rates = self._from_primary(base) or self._from_free_sources(base)

        if rates is None:
            # Caché stale como último recurso
            stale = self._cache.get(base)
            if stale:
                logger.warning("Usando tasas desactualizadas para base=%s.", base)
                return stale[0]
            raise RuntimeError(
                "No se pudo obtener tasas de cambio desde ninguna fuente."
            )

        self._cache_set(base, rates)
        return rates

    # ── API pública ────────────────────────────────────────────────────────────
    def get_rate(self, from_currency: str, to_currency: str) -> float:
        from_currency = from_currency.upper()
        to_currency   = to_currency.upper()

        if from_currency == to_currency:
            return 1.0

        rates = self._get_rates(from_currency)

        if to_currency not in rates:
            raise ValueError(f"Moneda no soportada: {to_currency}")

        return rates[to_currency]

    def convert(self, amount: float, from_currency: str, to_currency: str) -> dict:
        rate   = self.get_rate(from_currency, to_currency)
        result = round(amount * rate, 4)
        return {
            'amount':        amount,
            'from_currency': from_currency.upper(),
            'to_currency':   to_currency.upper(),
            'rate':          round(rate, 6),
            'result':        result,
        }
