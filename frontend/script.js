const form = document.getElementById('projectForm');
const sampleBtn = document.getElementById('sampleBtn');
const submitBtn = document.getElementById('submitBtn');

form.addEventListener('submit', async (event) => {
  event.preventDefault();
  submitBtn.disabled = true;
  submitBtn.textContent = 'Evaluating...';

  try {
    const payload = collectFormData(form);
    const response = await fetch('/api/evaluate', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify(payload),
    });

    if (!response.ok) {
      throw new Error(`Server responded with status ${response.status}`);
    }

    const result = await response.json();
    displayResult(result);
  } catch (error) {
    console.error('Evaluation error:', error);
    alert('Unable to evaluate the project right now. Check the Flask server logs and try again.');
  } finally {
    submitBtn.disabled = false;
    submitBtn.textContent = 'Evaluate Project';
  }
});

sampleBtn.addEventListener('click', () => {
  document.getElementById('project_name').value = 'Alpha Expansion';
  document.getElementById('project_type').value = 'product';
  document.getElementById('expected_cost').value = '500000';
  document.getElementById('expected_revenue').value = '700000';
  document.getElementById('duration_years').value = '3';
  document.getElementById('strategic_alignment').value = 'High';
  document.getElementById('risk_level').value = 'Medium';
  document.getElementById('is_strategic_override').value = 'false';
  document.getElementById('capacity_ok').value = 'true';
});

function collectFormData(formEl) {
  const formData = new FormData(formEl);
  const data = Object.fromEntries(formData.entries());

  data.expected_cost = parseFloat(data.expected_cost || '0');
  data.expected_revenue = parseFloat(data.expected_revenue || '0');
  data.duration_years = data.duration_years ? parseInt(data.duration_years, 10) : 1;
  data.is_strategic_override = data.is_strategic_override === 'true';
  data.capacity_ok = data.capacity_ok === 'true';

  return data;
}

function formatMoney(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—';
  return new Intl.NumberFormat('en-US', {
    style: 'currency',
    currency: 'USD',
    maximumFractionDigits: 0,
  }).format(value);
}

function formatPercent(value) {
  if (value === null || value === undefined || Number.isNaN(value)) return '—';
  return `${(value * 100).toFixed(1)}%`;
}

function displayResult(result) {
  const resultDiv = document.getElementById('result');
  const bannerDiv = document.getElementById('decisionBanner');
  const summaryDiv = document.getElementById('summary');
  const explanationList = document.getElementById('explanationList');

  const metricROI = document.getElementById('metricROI');
  const metricNPV = document.getElementById('metricNPV');
  const metricPayback = document.getElementById('metricPayback');
  const metricMargin = document.getElementById('metricMargin');

  const decision = result.decision || 'NO GO';
  resultDiv.classList.remove('hidden', 'go', 'no-go', 'conditional');

  if (decision === 'GO') {
    resultDiv.classList.add('go');
  } else if (decision === 'NO GO') {
    resultDiv.classList.add('no-go');
  } else {
    resultDiv.classList.add('conditional');
  }

  bannerDiv.textContent = `${decision}${result.project_name ? ` • ${result.project_name}` : ''}`;
  summaryDiv.textContent = result.summary || 'Decision computed successfully.';

  const metrics = result.metrics || {};
  metricROI.textContent = formatPercent(metrics.roi);
  metricNPV.textContent = formatMoney(metrics.npv);
  metricPayback.textContent = metrics.payback_years === null || metrics.payback_years === undefined ? '—' : `${metrics.payback_years} yr`;
  metricMargin.textContent = formatPercent(metrics.gross_margin);

  explanationList.innerHTML = '';
  const points = Array.isArray(result.explanation_points) ? result.explanation_points : [];
  if (points.length === 0) {
    const li = document.createElement('li');
    li.textContent = 'No detailed explanation was returned.';
    explanationList.appendChild(li);
  } else {
    points.forEach((pt) => {
      const li = document.createElement('li');
      li.textContent = pt;
      explanationList.appendChild(li);
    });
  }
}
