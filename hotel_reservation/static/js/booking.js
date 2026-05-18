/**
 * booking.js – Multi-step booking form logic
 * Handles: add-on quantity rows, hidden quantities JSON field
 */
document.addEventListener('DOMContentLoaded', function () {

    // ── Add-on checkboxes & quantity rows ──────────────────
    const checkboxes = document.querySelectorAll('.addon-checkbox');
    const quantitiesField = document.getElementById('id_add_on_quantities');

    function updateQuantitiesField() {
        if (!quantitiesField) return;
        const quantities = {};
        checkboxes.forEach(cb => {
            if (cb.checked) {
                const aoId = cb.value;
                const qtyInput = document.getElementById('qty_' + aoId);
                quantities[aoId] = qtyInput ? parseInt(qtyInput.value) || 1 : 1;
            }
        });
        quantitiesField.value = JSON.stringify(quantities);
    }

    checkboxes.forEach(cb => {
        cb.addEventListener('change', function () {
            const aoId = this.value;
            const qtyRow = document.getElementById('qty_row_' + aoId);
            if (qtyRow) {
                qtyRow.classList.toggle('d-none', !this.checked);
            }
            updateQuantitiesField();
        });
    });

    // Listen to quantity changes too
    document.querySelectorAll('[id^="qty_"]').forEach(input => {
        input.addEventListener('input', updateQuantitiesField);
    });

    // ── Min date enforcement ───────────────────────────────
    const today = new Date().toISOString().split('T')[0];
    const checkInInput = document.getElementById('id_check_in');
    const checkOutInput = document.getElementById('id_check_out');

    if (checkInInput) {
        checkInInput.setAttribute('min', today);
        checkInInput.addEventListener('change', function () {
            if (checkOutInput) {
                checkOutInput.setAttribute('min', this.value);
                if (checkOutInput.value && checkOutInput.value <= this.value) {
                    const next = new Date(this.value);
                    next.setDate(next.getDate() + 1);
                    checkOutInput.value = next.toISOString().split('T')[0];
                }
            }
        });
    }
    if (checkOutInput) {
        checkOutInput.setAttribute('min', today);
    }
});
