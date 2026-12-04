'use strict';

// Adapter data versi pertama: file CSV asli hasil PySpark ALS.
// Saat PostgreSQL tersedia, bagian loadCSV dapat diganti dengan endpoint PHP API
// tanpa mengubah HTML maupun komponen visual.
const SOURCES = {
  recommendations: '../results/rekomendasi_user1.csv',
  multi: '../results/rekomendasi_multiuser.csv',
  baseline: '../results/hasil_baseline.csv',
  evaluation: '../results/evaluasi_als_20persen.csv'
};

function parseCSV(content) {
  // Mendukung koma dan newline dalam judul ber-quote; mendukung UTF-8 BOM.
  const data = content.replace(/^\uFEFF/, '');
  const rows = [];
  let row = [];
  let field = '';
  let quoted = false;
  for (let i = 0; i < data.length; i++) {
    const ch = data[i];
    if (ch === '"') {
      if (quoted && data[i + 1] === '"') { field += '"'; i++; }
      else quoted = !quoted;
    } else if (ch === ',' && !quoted) {
      row.push(field); field = '';
    } else if ((ch === '\n' || ch === '\r') && !quoted) {
      if (ch === '\r' && data[i + 1] === '\n') i++;
      row.push(field); field = '';
      if (row.some(cell => cell.trim().length)) rows.push(row);
      row = [];
    } else { field += ch; }
  }
  row.push(field);
  if (row.some(cell => cell.trim().length)) rows.push(row);
  if (rows.length < 2) return [];
  const headers = rows.shift().map(s => s.trim());
  return rows.map(values => Object.fromEntries(headers.map((name, i) => [name, (values[i] || '').trim()])));
}

async function loadCSV(path) {
  const response = await fetch(path, { cache: 'no-store' });
  if (!response.ok) throw new Error(`${path} — HTTP ${response.status}`);
  return parseCSV(await response.text());
}

const intFmt = new Intl.NumberFormat('id-ID');
function decimals(value, digits = 4) {
  const n = Number(value);
  return Number.isFinite(n) ? n.toLocaleString('id-ID', { minimumFractionDigits: digits, maximumFractionDigits: digits }) : '—';
}
function integer(value) {
  const n = Number(value);
  return Number.isFinite(n) ? intFmt.format(n) : '—';
}
function text(tag, cls, content) {
  const el = document.createElement(tag);
  if (cls) el.className = cls;
  el.textContent = content;
  return el;
}
function extractYear(title) {
  const match = title.match(/\((\d{4})\)\s*$/);
  return match ? match[1] : '';
}
function withoutYear(title) { return title.replace(/\s*\(\d{4}\)\s*$/, ''); }
const palettes = [
  ['#4c358d','#11182f'], ['#176075','#142139'], ['#8c455c','#2f1a3c'],
  ['#635c24','#22243a'], ['#405879','#161b3d'], ['#763652','#271a3b'],
  ['#34576a','#151e33'], ['#65467e','#211b3b'], ['#3e6b61','#122630'],
  ['#7f5636','#31223f']
];
function posterPalette(id) {
  return palettes[Math.abs(Number(id) || 0) % palettes.length];
}

let recommended = [];
let activeUserId = 1;
let recommendationSource = 'csv';
function phpMode() {
  // Python server lama: /web/; PHP server: / (document root = web)
  return !window.location.pathname.startsWith('/web/');
}
async function getAPI(endpoint) {
  const response = await fetch(endpoint, { cache: 'no-store' });
  if (!response.ok) throw new Error(`API HTTP ${response.status}`);
  return await response.json();
}
function renderMovies(query = '') {
  const target = document.getElementById('recommendations-grid');
  target.replaceChildren();
  const matches = recommended.filter(movie => [movie.title, movie.genres, movie.movieId]
    .join(' ').toLowerCase().includes(query.toLowerCase().trim()));
  if (!matches.length) {
    const empty = text('div', 'empty-state', '');
    empty.append(text('h3', '', recommended.length ? 'Film tidak ditemukan' : 'Data rekomendasi belum tersedia'));
    empty.append(text('p', '', recommended.length
      ? 'Coba kata kunci judul atau genre lainnya.'
      : 'Pastikan hasil rekomendasi untuk User ID yang dipilih sudah diekspor, atau gunakan User 1.'));
    target.append(empty); return;
  }
  matches.forEach((movie, index) => {
    const rank = recommended.indexOf(movie) + 1;
    const card = text('article', 'film-card', '');
    const poster = text('div', 'poster', '');
    const colors = posterPalette(movie.movieId);
    poster.style.setProperty('--poster1', colors[0]);
    poster.style.setProperty('--poster2', colors[1]);
    poster.append(text('span', 'ranking', `#${rank}`));
    poster.append(text('div', 'poster-title', withoutYear(movie.title)));
    poster.append(text('span', 'poster-year', extractYear(movie.title)));
    const info = text('div', 'film-info', '');
    info.append(text('h3', '', movie.title));
    info.append(text('span', 'genre', (movie.genres || 'Genre tidak tersedia').replaceAll('|', ' · ')));
    const score = text('div', 'film-score', '');
    score.append(text('span', '', 'Skor ALS mentah'));
    score.append(text('strong', '', decimals(movie.prediksi_rating, 2)));
    info.append(score); card.append(poster, info); target.append(card);
  });
}

async function loadRecommendations() {
  try {
    let rows;
    if (phpMode()) {
      const result = await getAPI(`api/recommendations.php?user_id=${activeUserId}`);
      rows = result.items || [];
      recommendationSource = result.source || 'csv';
    } else {
      try {
        const multi = await loadCSV(SOURCES.multi);
        rows = multi.filter(row => Number(row.userId) === activeUserId);
        if (!rows.length && activeUserId === 1) rows = await loadCSV(SOURCES.recommendations);
      } catch {
        rows = activeUserId === 1 ? await loadCSV(SOURCES.recommendations) : [];
      }
      recommendationSource = 'csv';
    }
    recommended = rows.filter(row => Number(row.userId) === activeUserId)
      .sort((a, b) => Number(b.prediksi_rating) - Number(a.prediksi_rating));
    document.getElementById('rekomendasi-title').textContent =
      `Rekomendasi untuk User ${activeUserId}`;
    document.querySelector('.user-selection').textContent =
      `Pengguna #${activeUserId} · ${recommended.length} rekomendasi tersedia`;
    document.querySelector('.user-icon').textContent = `U${activeUserId}`;
    const first = recommended[0];
    document.querySelector('#rekomendasi .section-heading p').textContent =
      first?.model_version?.includes('multi')
        ? 'Rekomendasi dari model multiuser tambahan; metrik dashboard merupakan eksperimen baseline 20% yang berbeda.'
        : 'Rekomendasi ALS yang telah dihitung; pengguna lain hanya tersedia jika hasilnya sudah diekspor.';
    renderMovies(document.getElementById('search').value);
    return true;
  } catch (err) {
    console.warn('Rekomendasi tidak dapat dimuat:', err);
    recommended = [];
    renderMovies();
    document.querySelector('.user-selection').textContent = 'Sumber rekomendasi belum tersedia';
    return false;
  }
}

function buildBar(value, max, which) {
  const line = text('div', 'bar-line', '');
  const bg = text('div', 'bar-bg', '');
  const fill = text('div', `bar-fill ${which}`, '');
  fill.style.width = `${Math.max(1, Math.min(100, value / max * 100))}%`;
  bg.append(fill);
  line.append(bg, text('span', 'bar-val', decimals(value)));
  return line;
}
function renderChart(data) {
  const target = document.getElementById('chart-rows'); target.replaceChildren();
  if (!data.length) { target.append(text('div', 'data-loading', 'Belum ada data hasil baseline.')); return; }
  const rows4 = data.find(row => Number(row.Sampel_Persen) === 4);
  const rows20 = data.find(row => Number(row.Sampel_Persen) === 20);
  for (const [metric, key] of [['RMSE','Testing_RMSE'],['MAE','Testing_MAE']]) {
    const val4 = Number(rows4?.[key]);
    const val20 = Number(rows20?.[key]);
    if (!Number.isFinite(val4) || !Number.isFinite(val20)) continue;
    const row = text('div', 'chart-row', '');
    row.append(text('div', 'chart-label', metric));
    const bars = text('div', 'bar-track', '');
    const max = Math.max(val4, val20, 0.00001) * 1.12;
    bars.append(buildBar(val4, max, 'four'), buildBar(val20, max, 'twenty'));
    row.append(bars); target.append(row);
  }
}

async function loadMetrics() {
  let loaded = false;
  let baseline, evaluation;
  try {
    if (phpMode()) {
      const data = await getAPI('api/metrics.php');
      baseline = data.baseline || [];
      evaluation = data.evaluation || [];
    } else {
      [baseline, evaluation] = await Promise.all([
        loadCSV(SOURCES.baseline), loadCSV(SOURCES.evaluation)
      ]);
    }
    renderChart(baseline);
    const latest = evaluation[0];
    if (!latest) throw new Error('Data evaluasi kosong');
    const fields = {
      'rmse-number': decimals(latest.Testing_RMSE),
      'coverage-number': `${decimals(latest.Coverage_Persen, 2)}%`,
      'train-count': integer(latest.Jumlah_Training),
      'test-count': integer(latest.Jumlah_Testing),
      'pred-count': integer(latest.Jumlah_Prediksi_Testing),
      'train-rmse': decimals(latest.Training_RMSE),
      'train-mae': decimals(latest.Training_MAE),
      'test-mae': decimals(latest.Testing_MAE)
    };
    for (const [id, value] of Object.entries(fields)) {
      document.getElementById(id).textContent = value;
    }
    document.getElementById('rmse-caption').textContent = 'Testing · subset 20%';
    document.getElementById('coverage-caption').textContent = 'Prediksi test set valid';
    loaded = true;
  } catch (err) {
    console.warn('Metrik tidak dapat dimuat:', err);
    document.getElementById('chart-rows').textContent = 'Metrik belum tersedia.';
  }
  return loaded;
}

function setUpNav() {
  const links = document.querySelectorAll('[data-nav]');
  links.forEach(link => link.addEventListener('click', () => {
    links.forEach(item => item.classList.remove('active'));
    link.classList.add('active');
    const sidebar = document.querySelector('.sidebar');
    sidebar.classList.remove('open');
    document.getElementById('menu-toggle').setAttribute('aria-expanded', 'false');
  }));
  document.getElementById('menu-toggle').addEventListener('click', () => {
    const sidebar = document.querySelector('.sidebar');
    const open = sidebar.classList.toggle('open');
    document.getElementById('menu-toggle').setAttribute('aria-expanded', String(open));
  });
  document.getElementById('search').addEventListener('input', e => renderMovies(e.target.value));
  document.getElementById('user-load').addEventListener('click', async () => {
    const input = document.getElementById('user-id');
    const next = Number(input.value);
    if (!Number.isSafeInteger(next) || next < 1 || next > 2147483647) {
      window.alert('User ID harus bilangan bulat positif.');
      return;
    }
    activeUserId = next;
    await loadRecommendations();
    document.getElementById('source-status').textContent =
      recommendationSource === 'postgresql' ? 'PostgreSQL aktif' : 'Hasil CSV aktif';
  });
}

async function main() {
  setUpNav();
  const [recommendations, metrics] = await Promise.all([loadRecommendations(), loadMetrics()]);
  const status = document.getElementById('source-status');
  status.textContent = recommendations && metrics ? (recommendationSource === 'postgresql' ? 'PostgreSQL aktif' : 'Hasil CSV aktif') : 'Periksa sumber data';
  if (!(recommendations && metrics)) document.querySelector('.status-dot').style.background = '#ffd17e';
}
main();
