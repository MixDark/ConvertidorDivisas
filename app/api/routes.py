from flask import Blueprint, render_template, request, jsonify
import os
from app.services.exchange_service import ExchangeRateService, SUPPORTED_CURRENCIES

bp = Blueprint('api', __name__)

exchange_service = ExchangeRateService(
    primary_api_key=os.getenv('TRM_API_KEY', ''),
    cache_seconds=300,
)


@bp.route('/', methods=['GET'])
def index():
    return render_template('index.html')


@bp.route('/currencies', methods=['GET'])
def currencies():
    """Devuelve el catálogo de monedas soportadas."""
    return jsonify(SUPPORTED_CURRENCIES)


@bp.route('/convertir', methods=['POST'])
def convertir():
    data = request.get_json(silent=True) or {}
    try:
        amount        = float(data.get('amount', 0))
        from_currency = str(data.get('from_currency', 'COP')).upper()[:3]
        to_currency   = str(data.get('to_currency',   'USD')).upper()[:3]

        if amount <= 0:
            return jsonify({'error': 'Ingresa un valor mayor a cero.'}), 400

        if from_currency not in SUPPORTED_CURRENCIES:
            return jsonify({'error': f'Moneda de origen no válida: {from_currency}'}), 400
        if to_currency not in SUPPORTED_CURRENCIES:
            return jsonify({'error': f'Moneda de destino no válida: {to_currency}'}), 400

        result = exchange_service.convert(amount, from_currency, to_currency)
        return jsonify(result)

    except (ValueError, TypeError) as e:
        return jsonify({'error': f'Valor inválido: {e}'}), 400
    except RuntimeError as e:
        return jsonify({'error': str(e)}), 503
