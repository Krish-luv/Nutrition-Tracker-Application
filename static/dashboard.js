// Run only on dashboard page
if (document.querySelector('.dashboard-container')) {
    loadDashboard();
}

async function loadDashboard() {

    const foodRes   = await fetch('/api/food-today');
    const waterRes  = await fetch('/api/water-today');
    const sleepRes  = await fetch('/api/sleep-today');
    const targetRes = await fetch('/api/targets');

    const foodData   = await foodRes.json();
    const waterData  = await waterRes.json();
    const sleepData  = await sleepRes.json();
    const targetData = await targetRes.json();

    // Update progress bars
    updateBar('calories', foodData.total_calories, targetData.daily_calories);
    updateBar('protein',  foodData.total_proteins,  targetData.daily_protein);
    updateBar('carbs',    foodData.total_carbs,     targetData.daily_carbs);
    updateBar('fats',     foodData.total_fats,      targetData.daily_fats);
    updateBar('water',    waterData.total_ml,       targetData.daily_water_ml);

    // Sleep
    if (sleepData.hours) {
        const pct = Math.min((sleepData.hours / 8) * 100, 100);
        document.getElementById('sleep-hours').textContent   = sleepData.hours;
        document.getElementById('sleep-bar').style.width     = `${pct}%`;
        document.getElementById('sleep-quality').textContent = sleepData.quality;
        document.getElementById('sleep-status').textContent  = getStatus(pct);
        colorBar('sleep-bar', pct);
    }

    // BMI — inside loadDashboard so targetData is accessible
    if (targetData.bmi) {
        document.getElementById('bmi-value').textContent    = targetData.bmi;
        document.getElementById('bmi-category').textContent = getBMICategory(targetData.bmi);
    }
}


function updateBar(name, consumed, target) {
    const pct = Math.min((consumed / target) * 100, 100);

    // Parse to float first before rounding
    document.getElementById(`${name}-consumed`).textContent = consumed ? parseFloat(consumed).toFixed(1) : 0;
    document.getElementById(`${name}-target`).textContent   = target   ? parseFloat(target).toFixed(1)   : 0;
    document.getElementById(`${name}-bar`).style.width      = `${pct}%`;
    document.getElementById(`${name}-status`).textContent   = getStatus(pct);

    colorBar(`${name}-bar`, pct);
}

function colorBar(barId, pct) {
    const bar = document.getElementById(barId);
    if (pct >= 100) bar.style.background = '#e53e3e';
    else if (pct >= 75) bar.style.background = '#38a169';
    else bar.style.background = '#d69e2e';
}


function getStatus(pct) {
    if (pct >= 100) return '❌ Over target';
    if (pct >= 75)  return '✅ On track';
    return '⚠️ Below target';
}


function getBMICategory(bmi) {
    if (bmi < 18.5) return '⚠️ Underweight';
    if (bmi < 25)   return '✅ Normal';
    if (bmi < 30)   return '⚠️ Overweight';
    return '❌ Obese';
}