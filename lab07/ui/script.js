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

function updateLiveHud() {
  const brand = document.getElementById('brand').value;
  const model = document.getElementById('model').value;
  const year = document.getElementById('year').value;
  const tag = document.getElementById('livePreviewTag');
  if (tag && brand && model) {
    tag.textContent = `Selected: ${brand} ${model} • ${year}`;
  }
}

async function loadOptions() {
  const res = await fetch('/options');
  optionsData = await res.json();

  if (optionsData.total_records) {
    document.getElementById('datasetBadge').textContent = `${optionsData.total_records.toLocaleString()} Verified Market Listings`;
  }

  const yearInput = document.getElementById('year');
  yearInput.min = 1915;
  yearInput.max = 2020;

  populateSelect('brand', optionsData.brands, 'Toyota');
  populateSelect('condition', optionsData.conditions, 'Used');
  populateSelect('fuel', optionsData.fuels, 'Petrol');
  populateSelect('registered_city', optionsData.registered_cities, 'Karachi');
  populateSelect('transaction_type', optionsData.transaction_types, 'Cash');

  document.getElementById('brand').addEventListener('change', () => updateModels());
  document.getElementById('model').addEventListener('change', () => syncYearAndKms());
  document.getElementById('year').addEventListener('input', updateLiveHud);

  updateModels('Corolla XLI');
}

function updateModels(defaultModel = null) {
  const brand = document.getElementById('brand').value;
  const models = optionsData.models_by_brand[brand] || [];
  populateSelect('model', models, defaultModel);
  syncYearAndKms();
}

function syncYearAndKms() {
  const brand = document.getElementById('brand').value;
  const model = document.getElementById('model').value;
  const yearInput = document.getElementById('year');
  yearInput.min = 1915;
  yearInput.max = 2020;

  const meta = (optionsData.years_by_model || {})[`${brand}||${model}`];
  if (meta) {
    yearInput.value = Math.min(2020, Math.max(1915, meta.median_year));
    document.getElementById('kms_driven').value = meta.median_kms;
    document.getElementById('modelYearHint').textContent =
      `Allowed Year: 1915–2020 • ${brand} ${model} in CSV: ${meta.min_year}–${meta.max_year}`;
  } else {
    document.getElementById('modelYearHint').textContent = 'Allowed Manufacturing Year: 1915–2020';
  }
  updateLiveHud();
}

document.getElementById('predictForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const btn = document.getElementById('submitBtn');
  btn.textContent = 'Calculating...';

  const yearVal = parseInt(document.getElementById('year').value, 10);
  if (yearVal < 1915 || yearVal > 2020) {
    alert('Manufacturing Year must be between 1915 and 2020.');
    btn.textContent = 'Calculate Estimated Price';
    return;
  }

  const payload = {
    brand: document.getElementById('brand').value,
    model: document.getElementById('model').value,
    year: yearVal,
    condition: document.getElementById('condition').value,
    fuel: document.getElementById('fuel').value,
    registered_city: document.getElementById('registered_city').value,
    transaction_type: document.getElementById('transaction_type').value,
    kms_driven: parseFloat(document.getElementById('kms_driven').value),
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
    document.getElementById('exactPkrOut').textContent = `Exact Estimated Price: PKR ${data.predicted_price_pkr.toLocaleString()}`;
    document.getElementById('rangeOut').textContent = `Fair Market Range: PKR ${data.price_range_min_lakhs} – ${data.price_range_max_lakhs} Lakhs`;
    document.getElementById('mileageOut').textContent = `${data.estimated_mileage_kmpl} km/l`;
    document.getElementById('conditionOut').textContent = data.condition_rating;
    document.getElementById('demandOut').textContent = data.market_demand;
    document.getElementById('ageOut').textContent = `${data.vehicle_age} Years`;

    const resultCard = document.getElementById('resultCard');
    resultCard.classList.remove('hidden');
    resultCard.scrollIntoView({ behavior: 'smooth' });
  } finally {
    btn.textContent = 'Calculate Estimated Price';
  }
});

loadOptions();
