let optionsData = {};

function populateSelect(id, items, defaultVal = null) {
  const el = document.getElementById(id);
  el.innerHTML = '';
  items.forEach(item => {
    const opt = new Option(item, item);
    if (defaultVal && item === defaultVal) opt.selected = true;
    el.add(opt);
  });
}

async function loadOptions() {
  const res = await fetch('/options');
  optionsData = await res.json();

  populateSelect('brand', optionsData.brands, 'Toyota');
  populateSelect('condition', optionsData.conditions, 'Used');
  populateSelect('fuel_type', optionsData.fuel_types, 'Petrol');
  populateSelect('registered_city', optionsData.registered_cities, 'Islamabad');
  populateSelect('seller_type', optionsData.seller_types, 'Individual');
  populateSelect('transmission', optionsData.transmissions, 'Automatic');

  const brandSel = document.getElementById('brand');
  brandSel.addEventListener('change', updateModels);
  updateModels('Corolla');
}

function updateModels(defaultModel = null) {
  const brand = document.getElementById('brand').value;
  const models = optionsData.models_by_brand[brand] || [];
  populateSelect('model', models, defaultModel);
}

document.getElementById('predictForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = document.getElementById('submitBtn');
  btn.textContent = 'Calculating...';

  const payload = {
    brand: document.getElementById('brand').value,
    model: document.getElementById('model').value,
    year: parseInt(document.getElementById('year').value, 10),
    condition: document.getElementById('condition').value,
    fuel_type: document.getElementById('fuel_type').value,
    registered_city: document.getElementById('registered_city').value,
    seller_type: document.getElementById('seller_type').value,
    transmission: document.getElementById('transmission').value,
    mileage: parseFloat(document.getElementById('mileage').value),
  };

  try {
    const res = await fetch('/predict', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });
    const data = await res.json();

    document.getElementById('vehicleSummary').textContent = `${payload.year} ${payload.brand} ${payload.model} • ${payload.registered_city}`;
    document.getElementById('priceOut').textContent = `PKR ${data.predicted_price_lakhs} Lakhs`;
    document.getElementById('rangeOut').textContent = `Fair Market Range: PKR ${data.price_range_min_lakhs} – ${data.price_range_max_lakhs} Lakhs`;
    document.getElementById('mileageOut').textContent = `${data.estimated_mileage_kmpl} km/l`;
    document.getElementById('conditionOut').textContent = data.condition_rating;
    document.getElementById('demandOut').textContent = data.market_demand;

    const resultCard = document.getElementById('resultCard');
    resultCard.classList.remove('hidden');
    resultCard.scrollIntoView({ behavior: 'smooth' });
  } finally {
    btn.textContent = 'Calculate Estimated Value';
  }
});

loadOptions();
