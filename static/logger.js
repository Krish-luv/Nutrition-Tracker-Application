// ── Water Logging ──
// Only run on home page
if (document.getElementById('log-water-btn')) {
    document.getElementById('log-water-btn').addEventListener('click', async () => {
        const amount_ml = document.getElementById('water-input').value;

        if (!amount_ml) {
            alert('Please enter amount.');
            return;
        }

        const res = await fetch('/api/log-water', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ amount_ml: parseInt(amount_ml) })
        });

        const data = await res.json();
        alert(data.message || data.error);
    });
}

// ── Sleep Logging ──
if (document.getElementById('log-sleep-btn')) {
    document.getElementById('log-sleep-btn').addEventListener('click', async () => {
        const hours = document.getElementById('sleep-hours').value;
        const quality = document.getElementById('sleep-quality').value;

        if (!hours) {
            alert('Please enter hours slept.');
            return;
        }

        const res = await fetch('/api/log-sleep', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ hours: parseFloat(hours), quality })
        });

        const data = await res.json();
        alert(data.message || data.error);
    });
}