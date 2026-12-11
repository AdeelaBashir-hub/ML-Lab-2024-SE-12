let optionsData = {};

async function loadOptions() {
  const res = await fetch('/options');
  optionsData = await res.json();

  const brandSel = document.getElementById('brand');
  const fuelSel = document.getElementById('fuel_type');
  const transSel = document.getElementById('transmission');

  optionsData.brands.forEach(b => brandSel.add(new Option(b, b)));
  optionsData.fuel_types.forEach(f => fuelSel.add(new Option(f, f)));
  optionsData.transmissions.forEach(t => transSel.add(new Option(t, t)));

  brandSel.addEventListener('change', updateModels);
  updateModels();
}

function updateModels() {
  const brand = document.getElementById('brand').value;
  const modelSel = document.getElementById('model');
  modelSel.innerHTML = '';
  (optionsData.models_by_brand[brand] || []).forEach(m => modelSel.add(new Option(m, m)));
}

document.getElementById('predictForm').addEventListener('submit', async (e) => {
  e.preventDefault();
  const payload = {
    brand: document.getElementById('brand').value,
    model: document.getElementById('model').value,
    year: parseInt(document.getElementById('year').value, 10),
    mileage: parseFloat(document.getElementById('mileage').value),
    fuel_type: document.getElementById('fuel_type').value,
    transmission: document.getElementById('transmission').value,
  };

  const res = await fetch('/predict', {
    method: 'POST',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify(payload),
  });
  const data = await res.json();

  document.getElementById('priceOut').textContent = `PKR ${data.predicted_price_lakhs} Lakhs`;
  document.getElementById('mileageOut').textContent = `${data.estimated_mileage_kmpl} km/l`;
  document.getElementById('conditionOut').textContent = data.condition_rating;
  document.getElementById('resultCard').classList.remove('hidden');
});

loadOptions();
