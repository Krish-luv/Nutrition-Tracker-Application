// Only run on dashboard page
if (document.querySelector('.dashboard-container')) {

    let chart     = null;
    let chartData = null;

    async function loadMonthlyGraph() {
        const res = await fetch('/api/monthly-data');
        chartData  = await res.json();
        showGraph('calories');
    }

    window.showGraph = function(type) {

        document.querySelectorAll('.tab-btn').forEach(b => b.classList.remove('active'));
        document.getElementById(`tab-${type}`).classList.add('active');

        const labels = chartData[type].map(d => d.date);
        const values = chartData[type].map(d => d.value);

        const colors = {
            calories: '#e53e3e',
            water:    '#3182ce',
            sleep:    '#805ad5'
        };

        if (chart) chart.destroy();

        chart = new Chart(
            document.getElementById('monthly-chart'),
            {
                type: 'line',
                data: {
                    labels,
                    datasets: [{
                        data:            values,
                        borderColor:     colors[type],
                        backgroundColor: colors[type] + '22',
                        fill:            true,
                        tension:         0.3
                    }]
                },
                options: {
                    plugins: { legend: { display: false } },
                    scales:  { y: { beginAtZero: true } }
                }
            }
        );
    }

    loadMonthlyGraph();

} // end dashboard check