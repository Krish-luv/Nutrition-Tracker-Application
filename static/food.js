if (document.getElementById('food-input')) {

    let selectedFoodName   = '';
    let selectedFoodItemId = '';

    const foodInput        = document.getElementById('food-input');
    const autocompleteList = document.getElementById('autocomplete-list');
    const servingGroup     = document.getElementById('serving-group');
    const servingSelect    = document.getElementById('serving-select');
    const nutritionResult  = document.getElementById('nutrition-result');
    const nutritionBody    = document.getElementById('nutrition-body');
    const logFoodBtn       = document.getElementById('log-food-btn');

    foodInput.addEventListener('input', async () => {
        const query = foodInput.value.trim();
        if (!query) {
            autocompleteList.innerHTML = '';
            return;
        }
        const res  = await fetch(`/api/search?q=${encodeURIComponent(query)}`);
        const data = await res.json();
        autocompleteList.innerHTML = data
            .map(name => `<li onclick="selectFood('${name}')">${name}</li>`)
            .join('');
    });

    window.selectFood = async function(foodName) {
        selectedFoodName   = foodName;
        foodInput.value    = foodName;
        autocompleteList.innerHTML = '';
        const res  = await fetch(`/api/serving-sizes?food_name=${encodeURIComponent(foodName)}`);
        const data = await res.json();
        servingSelect.innerHTML = data
            .map(s => `<option value="${s.serving_size}" data-id="${s.id}">${s.serving_size}</option>`)
            .join('');
        servingGroup.classList.remove('hidden');
        fetchNutrition();
    }

    servingSelect.addEventListener('change', fetchNutrition);

    async function fetchNutrition() {
        const servingSize  = servingSelect.value;
        selectedFoodItemId = servingSelect.options[servingSelect.selectedIndex].dataset.id;
        const res  = await fetch('/api/nutrition', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ food_name: selectedFoodName, serving_size: servingSize })
        });
        const data = await res.json();
        nutritionBody.innerHTML = `
            <tr><td>Calories</td><td>${data.calories} kcal</td></tr>
            <tr><td>Protein</td><td>${data.proteins} g</td></tr>
            <tr><td>Carbs</td><td>${data.carbs} g</td></tr>
            <tr><td>Fats</td><td>${data.fats} g</td></tr>
        `;
        nutritionResult.classList.remove('hidden');
    }

    logFoodBtn.addEventListener('click', async () => {
        const res  = await fetch('/api/log-food', {
            method:  'POST',
            headers: { 'Content-Type': 'application/json' },
            body:    JSON.stringify({ food_item_id: selectedFoodItemId, quantity: 1 })
        });
        const data = await res.json();
        alert(data.message || data.error);
    });

} // end home page check