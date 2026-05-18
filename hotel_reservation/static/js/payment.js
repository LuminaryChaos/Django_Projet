/**
 * payment.js – Simulated payment form input formatting
 */
document.addEventListener('DOMContentLoaded', function () {

    const cardNumberInput = document.getElementById('id_card_number');
    const expiryInput = document.getElementById('id_expiry');
    const cvvInput = document.getElementById('id_cvv');
    const payMethodRadios = document.querySelectorAll('input[name="payment_method"]');
    const cardDetails = document.getElementById('cardDetails');

    // ── Card number formatting (groups of 4) ──────────────
    if (cardNumberInput) {
        cardNumberInput.addEventListener('input', function () {
            let value = this.value.replace(/\D/g, '').substring(0, 16);
            this.value = value.replace(/(.{4})/g, '$1 ').trim();
        });
    }

    // ── Expiry formatting (MM/YY) ──────────────────────────
    if (expiryInput) {
        expiryInput.addEventListener('input', function () {
            let value = this.value.replace(/\D/g, '').substring(0, 4);
            if (value.length >= 2) {
                value = value.substring(0, 2) + '/' + value.substring(2);
            }
            this.value = value;
        });
    }

    // ── CVV: digits only ───────────────────────────────────
    if (cvvInput) {
        cvvInput.addEventListener('input', function () {
            this.value = this.value.replace(/\D/g, '').substring(0, 4);
        });
    }

    const paypalDetails = document.getElementById('paypalDetails');
    const bankDetails = document.getElementById('bankDetails');

    function togglePaymentSections() {
        const selected = document.querySelector('input[name="payment_method"]:checked');
        if (!selected) return;

        const isCard = selected.value === 'credit_card' || selected.value === 'debit_card';
        const isPayPal = selected.value === 'paypal';
        const isBank = selected.value === 'bank_transfer';

        if (cardDetails) cardDetails.style.display = isCard ? 'block' : 'none';
        if (paypalDetails) paypalDetails.style.display = isPayPal ? 'block' : 'none';
        if (bankDetails) bankDetails.style.display = isBank ? 'block' : 'none';
    }

    const methodCards = document.querySelectorAll('.payment-method-card');
    function updateMethodActive() {
        const selected = document.querySelector('input[name="payment_method"]:checked');
        methodCards.forEach(card => card.classList.remove('active'));
        if (selected) {
            const selectedLabel = selected.closest('label');
            if (selectedLabel) selectedLabel.classList.add('active');
        }
    }

    payMethodRadios.forEach(radio => {
        radio.addEventListener('change', () => {
            togglePaymentSections();
            updateMethodActive();
        });
    });
    togglePaymentSections();
    updateMethodActive();

    // ── Pay button loading state ───────────────────────────
    const payForm = document.querySelector('form');
    if (payForm) {
        payForm.addEventListener('submit', function () {
            const btn = this.querySelector('button[type="submit"]');
            if (btn) {
                btn.innerHTML = '<span class="spinner-border spinner-border-sm me-2"></span>Processing...';
                btn.disabled = true;
            }
        });
    }
});
