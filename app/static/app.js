// app/static/app.js
'use strict';

// ─── DOM refs ────────────────────────────────────────────────────────────────
const fromSelect = document.getElementById('from-currency');
const toSelect = document.getElementById('to-currency');
const amountInput = document.getElementById('amount');
const resultDisplay = document.getElementById('result-display');
const rateBar = document.getElementById('rate-bar');
const rateText = document.getElementById('rate-text');
const btnConvert = document.getElementById('btn-convertir');
const btnSwap = document.getElementById('btn-swap');

// ─── State ───────────────────────────────────────────────────────────────────
let currencies = {};   // { USD: {name, flag, symbol}, ... }
let lastResult = null; // last successful conversion data

// ─── Load currencies from backend ────────────────────────────────────────────
async function loadCurrencies() {
    try {
        const res = await fetch('/currencies');
        currencies = await res.json();

        populateSelect(fromSelect, 'COP');
        populateSelect(toSelect, 'USD');
    } catch (e) {
        console.error('Error cargando monedas:', e);
    }
}

function populateSelect(selectEl, defaultCode) {
    selectEl.innerHTML = '';
    Object.entries(currencies).forEach(([code, info]) => {
        const opt = document.createElement('option');
        opt.value = code;
        opt.textContent = `${code} — ${info.name}`;
        opt.title = info.name;
        if (code === defaultCode) opt.selected = true;
        selectEl.appendChild(opt);
    });
}

// ─── Formatting helpers ───────────────────────────────────────────────────────

/**
 * Parsea el texto del input eliminando separadores de miles (puntos en es-CO)
 * y convirtiendo la coma decimal a punto para JS.
 */
function getRawAmount() {
    const raw = amountInput.value
        .replace(/\./g, '')   // quitar separadores de miles
        .replace(',', '.');    // convertir decimal colombiano a JS
    return parseFloat(raw) || 0;
}

/**
 * Formatea un número con separador de miles (es-CO) y lo escribe en el input
 * sin mover el cursor al final si el usuario está escribiendo en el medio.
 */
function formatInputValue() {
    const raw = amountInput.value
        .replace(/\./g, '')
        .replace(',', '.');

    const num = parseFloat(raw);
    if (isNaN(num) || amountInput.value === '') return;

    // Detectar si hay parte decimal activa (el usuario escribió una coma)
    const hasDecimal = amountInput.value.includes(',');
    const decimalPart = hasDecimal ? amountInput.value.split(',')[1] : null;

    const formatted = new Intl.NumberFormat('es-CO', {
        maximumFractionDigits: 0,
    }).format(Math.floor(num)) + (hasDecimal ? ',' + (decimalPart ?? '') : '');

    if (amountInput.value !== formatted) {
        const pos = amountInput.selectionStart;
        const prevLen = amountInput.value.length;
        amountInput.value = formatted;
        // Reposicionar cursor compensando dígitos añadidos
        const diff = formatted.length - prevLen;
        amountInput.setSelectionRange(pos + diff, pos + diff);
    }
}

function formatAmount(value, code) {
    const maximumFractionDigits = ['JPY', 'CLP', 'COP', 'ARS'].includes(code) ? 0 : 2;
    try {
        return new Intl.NumberFormat('es-CO', {
            minimumFractionDigits: maximumFractionDigits,
            maximumFractionDigits: Math.max(maximumFractionDigits, 4),
        }).format(value) + ' ' + code;
    } catch {
        return `${value} ${code}`;
    }
}

function formatRate(from, to, rate) {
    // Si la tasa es < 1, mostrar la inversa (más legible).
    // Ej: en lugar de "1 COP = 0.000272 USD" → "1 USD = 3.676 COP"
    let displayFrom, displayTo, displayRate;
    if (rate < 1 && rate > 0) {
        displayFrom = to;
        displayTo = from;
        displayRate = 1 / rate;
    } else {
        displayFrom = from;
        displayTo = to;
        displayRate = rate;
    }

    const rateStr = displayRate >= 100
        ? new Intl.NumberFormat('es-CO', { maximumFractionDigits: 2 }).format(displayRate)
        : displayRate >= 1
            ? displayRate.toFixed(4).replace(/\.?0+$/, '')
            : displayRate.toFixed(6);

    return `1 ${displayFrom} = <strong>${rateStr} ${displayTo}</strong>`;
}

// ─── Count-up animation ───────────────────────────────────────────────────────
function animateCountUp(el, toValue, code) {
    const duration = 600;
    const start = performance.now();

    function step(now) {
        const p = Math.min((now - start) / duration, 1);
        const eased = 1 - Math.pow(1 - p, 3);
        const current = toValue * eased;
        el.textContent = formatAmount(current, code);
        if (p < 1) requestAnimationFrame(step);
    }
    requestAnimationFrame(step);
}

// ─── UI states ────────────────────────────────────────────────────────────────
function setLoading() {
    resultDisplay.className = 'result-display loading-state';
    resultDisplay.innerHTML = '<i class="fa-solid fa-circle-notch fa-spin-custom"></i> Calculando...';
    rateBar.classList.add('hidden');
    btnConvert.disabled = true;
}

function setSuccess(data) {
    resultDisplay.className = 'result-display';
    animateCountUp(resultDisplay, data.result, data.to_currency);

    rateBar.classList.remove('hidden');
    rateText.innerHTML = formatRate(data.from_currency, data.to_currency, data.rate);

    lastResult = data;
    btnConvert.disabled = false;
}

function setError(msg) {
    resultDisplay.className = 'result-display error-state';
    resultDisplay.textContent = msg || 'Error al convertir.';
    rateBar.classList.add('hidden');
    btnConvert.disabled = false;
}

function setPlaceholder() {
    resultDisplay.className = 'result-display placeholder';
    resultDisplay.textContent = '—';
    rateBar.classList.add('hidden');
}

// ─── Convert ─────────────────────────────────────────────────────────────────
async function doConvert() {
    const amount = getRawAmount();
    const from_currency = fromSelect.value;
    const to_currency = toSelect.value;

    if (!amount || amount <= 0) {
        amountInput.focus();
        // Shake input panel
        const panel = document.getElementById('panel-from');
        panel.style.borderColor = 'rgba(244,63,94,0.6)';
        setTimeout(() => { panel.style.borderColor = ''; }, 1400);
        return;
    }

    if (from_currency === to_currency) {
        setSuccess({
            result: amount,
            from_currency,
            to_currency,
            rate: 1,
        });
        return;
    }

    setLoading();

    try {
        const res = await fetch('/convertir', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ amount, from_currency, to_currency }),
        });

        const data = await res.json();

        if (!res.ok) {
            throw new Error(data.error || `Error ${res.status}`);
        }

        setSuccess(data);
    } catch (err) {
        console.error('Error en conversión:', err);
        setError(err.message);
    }
}

// ─── Swap button ──────────────────────────────────────────────────────────────
btnSwap.addEventListener('click', () => {
    const fromVal = fromSelect.value;
    const toVal = toSelect.value;

    fromSelect.value = toVal;
    toSelect.value = fromVal;

    // Si había un resultado, poner ese valor como nuevo input
    if (lastResult) {
        // Formatear el resultado anterior como nuevo monto de entrada
        const formatted = new Intl.NumberFormat('es-CO', { maximumFractionDigits: 4 }).format(lastResult.result);
        amountInput.value = formatted;
        doConvert();
    } else {
        setPlaceholder();
    }
});

// ─── Convert button ───────────────────────────────────────────────────────────
btnConvert.addEventListener('click', doConvert);

// ─── Enter key on amount input ────────────────────────────────────────────────
amountInput.addEventListener('keydown', (e) => {
    if (e.key === 'Enter') doConvert();
});

// ─── Reset result when user changes currency or clears input ─────────────────
fromSelect.addEventListener('change', setPlaceholder);
toSelect.addEventListener('change', setPlaceholder);
amountInput.addEventListener('input', () => {
    if (!amountInput.value) {
        setPlaceholder();
        return;
    }
    formatInputValue();
    setPlaceholder();
});

// ─── Init ─────────────────────────────────────────────────────────────────────
loadCurrencies();
