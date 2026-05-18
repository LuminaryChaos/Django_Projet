/**
 * calendar.js – FullCalendar integration for room availability
 * Expects: AVAILABILITY_URL (set inline in the template before this script)
 */
document.addEventListener('DOMContentLoaded', function () {
    const calendarEl = document.getElementById('availabilityCalendar');
    if (!calendarEl) return;

    const calendar = new FullCalendar.Calendar(calendarEl, {
        initialView: 'dayGridMonth',
        height: 380,
        headerToolbar: {
            left: 'prev',
            center: 'title',
            right: 'next'
        },
        validRange: {
            start: new Date().toISOString().split('T')[0]
        },
        events: function (info, successCallback, failureCallback) {
            fetch(AVAILABILITY_URL)
                .then(response => response.json())
                .then(data => successCallback(data))
                .catch(err => {
                    console.error('Failed to load availability:', err);
                    failureCallback(err);
                });
        },
        eventDisplay: 'background',
        dateClick: function (info) {
            // Pre-fill check-in date in booking widget
            const checkIn = document.getElementById('widgetCheckIn');
            const checkOut = document.getElementById('widgetCheckOut');
            if (checkIn && !checkIn.value) {
                checkIn.value = info.dateStr;
                if (checkOut) {
                    // Default to next day
                    const nextDay = new Date(info.date);
                    nextDay.setDate(nextDay.getDate() + 1);
                    checkOut.value = nextDay.toISOString().split('T')[0];
                }
            } else if (checkIn && checkOut && !checkOut.value) {
                if (info.dateStr > checkIn.value) {
                    checkOut.value = info.dateStr;
                }
            }
            // Trigger price update if function exists
            if (typeof updateNightsDisplay === 'function') {
                updateNightsDisplay();
            }
        },
        selectable: false,
        nowIndicator: true,
        eventColor: '#dc3545',
    });

    calendar.render();
});
