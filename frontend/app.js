const API_URL = '/predict';

const form       = document.getElementById('predict-form');
const submitBtn  = document.getElementById('submit-btn');
const btnText    = document.getElementById('btn-text');
const btnLoader  = document.getElementById('btn-loader');
const resultCard = document.getElementById('result-card');

form.addEventListener('submit', async (e) => {
  e.preventDefault();

  // ── Show loader ──
  btnText.classList.add('hidden');
  btnLoader.classList.remove('hidden');
  submitBtn.disabled = true;
  resultCard.classList.add('hidden');

  const payload = {
    age:                document.getElementById('age').value,
    gender:             document.getElementById('gender').value,
    chest_pain_type:    document.getElementById('chest_pain_type').value,
    resting_bp:         document.getElementById('resting_bp').value,
    cholesterol:        document.getElementById('cholesterol').value,
    fasting_blood_sugar:document.getElementById('fasting_blood_sugar').value,
    resting_ecg:        document.getElementById('resting_ecg').value,
    max_heart_rate:     document.getElementById('max_heart_rate').value,
    exercise_angina:    document.getElementById('exercise_angina').value,
    oldpeak:            document.getElementById('oldpeak').value,
    slope:              document.getElementById('slope').value,
    thal:               document.getElementById('thal').value,
  };

  try {
    const response = await fetch(API_URL, {
      method:  'POST',
      headers: { 'Content-Type': 'application/json' },
      body:    JSON.stringify(payload),
    });

    const data = await response.json();

    if (data.error) {
      alert('Error: ' + data.error);
      return;
    }

    showResult(data);

  } catch (err) {
    alert('Could not connect to backend. Make sure Flask is running on port 5000.');
    console.error(err);
  } finally {
    btnText.classList.remove('hidden');
    btnLoader.classList.add('hidden');
    submitBtn.disabled = false;
  }
});


function showResult(data) {
  const isPositive = data.prediction === 1;

  resultCard.className = 'result-card ' + (isPositive ? 'positive' : 'negative');

  document.getElementById('result-icon').textContent  = isPositive ? '⚠️' : '✅';
  document.getElementById('result-label').textContent = data.result;
  document.getElementById('result-prob').textContent  = `Probability: ${data.probability}%`;

  const riskBadge  = document.getElementById('risk-badge');
  riskBadge.textContent = `Risk: ${data.risk_level}`;
  riskBadge.className   = `badge ${data.risk_level}`;

  const modelBadge = document.getElementById('model-badge');
  modelBadge.textContent = `Model: ${data.model_used}`;
  modelBadge.className   = 'badge model-badge';

  resultCard.classList.remove('hidden');
  resultCard.scrollIntoView({ behavior: 'smooth', block: 'nearest' });
}
