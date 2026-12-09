'use strict';

/*
 * FlickSense v2
 * - Hanya menampilkan rekomendasi, metrik dan EDA dari hasil eksperimen yang nyata.
 * - Mode server Python: http://127.0.0.1:8000/web/ (CSV)
 * - Mode server PHP dengan root=web: http://127.0.0.1:8000/ (API + CSV fallback)
 * - Pembuatan komponen memakai textContent (bukan HTML dari data CSV).
 */

const PATHS = {
  rec1: '../results/rekomendasi_user1.csv',
  recMulti: '../results/rekomendasi_multiuser.csv',
  baseline: '../results/hasil_baseline.csv',
  evaluation: '../results/evaluasi_als_20persen.csv',
  genre: '../results/eda/top_10_genre.csv',
  ratings: '../results/eda/distribusi_rating.csv',
};

const $ = (selector) => document.querySelector(selector);
const fmt = new Intl.NumberFormat('id-ID');
const state = { user: 1, movies: [], genre: 'all', sort: 'score', source: 'csv', requestId: 0 };

function parseCSV(content) {
  const data = content.replace(/^\uFEFF/, '');
  const rows = [];
  let row = [], field = '', insideQuotes = false;
  for (let i = 0; i < data.length; i++) {
    const char = data[i];
    if (char === '"') {
      if (insideQuotes && data[i + 1] === '"') { field += '"'; i++; }
      else insideQuotes = !insideQuotes;
    } else if (char === ',' && !insideQuotes) {
      row.push(field); field = '';
    } else if ((char === '\r' || char === '\n') && !insideQuotes) {
      if (char === '\r' && data[i + 1] === '\n') i++;
      row.push(field); field = '';
      if (row.some(v => v.trim() !== '')) rows.push(row);
      row = [];
    } else { field += char; }
  }
  row.push(field);
  if (row.some(v => v.trim() !== '')) rows.push(row);
  if (rows.length < 2) return [];
  const headers = rows.shift().map(v => v.trim());
  return rows.map(cells => Object.fromEntries(
    headers.map((key, index) => [key, (cells[index] ?? '').trim()])
  ));
}

async function fetchCSV(path) {
  const response = await fetch(path, { cache: 'no-store' });
  if (!response.ok) throw new Error(`Tidak dapat membaca ${path} (HTTP ${response.status})`);
  return parseCSV(await response.text());
}

function phpMode() {
  // Jika server Python dijalankan pada root proyek, URL adalah /web/.
  return !window.location.pathname.startsWith('/web/');
}
async function fetchAPI(path) {
  const response = await fetch(`api/${path}`, { cache: 'no-store' });
  if (!response.ok) throw new Error(`API ${path}: HTTP ${response.status}`);
  return response.json();
}
function el(tag, className = '', value = '') {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (value !== '') node.textContent = value;
  return node;
}
function set(id, value) { const node = document.getElementById(id); if (node) node.textContent = value; }
function number(value, decimals = 0) {
  const n = Number(value);
  return Number.isFinite(n) && value !== '' && value !== null && value !== undefined
    ? n.toLocaleString('id-ID', { minimumFractionDigits: decimals, maximumFractionDigits: decimals })
    : '—';
}
function yearOf(title) { return String(title).match(/\((\d{4})\)\s*$/)?.[1] ?? ''; }
function titleWithoutYear(title) { return String(title).replace(/\s*\(\d{4}\)\s*$/, ''); }

const palettes = [
  ['#253a28','#a1bc75'],['#804d35','#d29f79'],['#354f54','#83b7ae'],
  ['#59404c','#c3948a'],['#443f74','#9a91d8'],['#6d6728','#b5b675'],
  ['#2b5d51','#a6b77e'],['#5b3f37','#c77e62'],['#495571','#8997b4'],
  ['#544c40','#bfaa83'],['#36504c','#78a59b']
];

function makeFilmCard(movie, originalRank) {
  const card = el('article', 'movie-card');
  const poster = el('div', 'movie-poster');
  const palette = palettes[Math.abs(Number(movie.movieId) || 0) % palettes.length];
  poster.style.setProperty('--p1', palette[0]);
  poster.style.setProperty('--p2', palette[1]);
  const top = el('div', 'poster-eyebrow');
  top.append(el('span', '', 'F S / COLLECTION'), el('span', 'poster-rank', String(originalRank).padStart(2, '0')));
  poster.append(top, el('div', 'poster-main', titleWithoutYear(movie.title || 'Tanpa judul')), el('div', 'poster-footer', `${yearOf(movie.title || '') || 'MOVIE'}   /   FLICKSENSE`));
  const info = el('div', 'movie-information');
  info.append(el('h3', 'movie-title', movie.title || 'Judul tidak tersedia'));
  info.append(el('p', 'movie-genres', (movie.genres || 'Genre tidak tersedia').replaceAll('|', ' · ')));
  const score = el('div', 'movie-score');
  score.append(el('span', '', 'SKOR ALS'), el('strong', '', number(movie.prediksi_rating, 2)));
  info.append(score); card.append(poster, info);
  return card;
}

function renderMovies() {
  const target = $('#recommendations-grid');
  const q = $('#search').value.toLocaleLowerCase('id-ID').trim();
  const matches = state.movies
    .filter(movie => (movie.title + ' ' + movie.genres + ' ' + movie.movieId)
      .toLocaleLowerCase('id-ID').includes(q))
    .filter(movie => state.genre === 'all' || String(movie.genres || '')
      .split('|').some(g => g.toLocaleLowerCase('id-ID') === state.genre.toLocaleLowerCase('id-ID')));
  if (state.sort === 'title') matches.sort((a,b) => a.title.localeCompare(b.title, 'id'));
  else if (state.sort === 'year') matches.sort((a,b) => Number(yearOf(b.title)) - Number(yearOf(a.title)));
  else matches.sort((a,b) => Number(b.prediksi_rating) - Number(a.prediksi_rating));

  target.replaceChildren();
  set('shown-count', number(matches.length));
  set('rec-counter', `${state.movies.length} film tersedia · User #${state.user}`);
  if (!matches.length) {
    const empty = el('div', 'empty-state');
    empty.append(el('h3', '', state.movies.length ? 'Belum ketemu film yang pas.' : 'Belum ada rekomendasi untuk pengguna ini.'));
    empty.append(el('p', '', state.movies.length
      ? 'Coba kata kunci atau genre lain. Kamu juga bisa reset filter.'
      : 'Ekspor rekomendasi untuk User ID ini terlebih dahulu, atau kembali ke User 1 untuk data yang sudah tersedia.'));
    target.append(empty);
  } else {
    const fragment = document.createDocumentFragment();
    matches.forEach(movie => fragment.append(makeFilmCard(movie, state.movies.indexOf(movie)+1)));
    target.append(fragment);
  }
  target.setAttribute('aria-busy', 'false');
}

async function loadRecommendations() {
  const requestId = ++state.requestId;
  const target = $('#recommendations-grid');
  target.setAttribute('aria-busy', 'true');
  target.replaceChildren(el('div', 'empty-state', 'Memuat rekomendasi…'));
  try {
    let rows, source;
    if (phpMode()) {
      const data = await fetchAPI(`recommendations.php?user_id=${encodeURIComponent(state.user)}`);
      rows = data.items ?? [];
      source = data.source ?? 'csv';
    } else {
      try {
        rows = (await fetchCSV(PATHS.recMulti)).filter(r => Number(r.userId) === state.user);
        if (rows.length === 0 && state.user === 1) rows = await fetchCSV(PATHS.rec1);
      } catch {
        rows = state.user === 1 ? await fetchCSV(PATHS.rec1) : [];
      }
      source = 'csv';
    }
    if (requestId !== state.requestId) return false;
    state.movies = rows.filter(row => Number(row.userId) === state.user)
      .sort((a,b) => Number(b.prediksi_rating) - Number(a.prediksi_rating));
    state.source = source;
    set('rec-context', state.movies.some(m => String(m.model_version || '').includes('multi'))
      ? `User ${state.user}: rekomendasi dari eksperimen multiuser; metrik 20% di bawah berasal dari model berbeda.`
      : `User ${state.user}: daftar film dari keluaran ALS, bukan pilihan acak.`);
    renderMovies();
    return true;
  } catch(err) {
    if (requestId !== state.requestId) return false;
    console.error('Tidak dapat memuat rekomendasi:', err);
    state.movies = []; renderMovies(); toast('Data rekomendasi tidak tersedia. Periksa server dan berkas CSV.');
    return false;
  }
}

function bar(value, max, variant) {
  const row = el('div','bar-line');
  const background = el('div','bar-bg');
  const fill = el('div',`bar-fill ${variant}`);
  fill.style.width = `${Math.min(100, Math.max(0, value / max * 100))}%`;
  background.append(fill); row.append(background,el('span','bar-val',number(value,4)));
  return row;
}
function drawMetrics(rows) {
  const parent = $('#chart-rows'); parent.replaceChildren();
  const row4 = rows.find(x => Number(x.Sampel_Persen) === 4);
  const row20 = rows.find(x => Number(x.Sampel_Persen) === 20);
  if (!row4 || !row20) { parent.textContent = 'Metrik pembanding belum lengkap.';return; }
  for (const [name,key] of [['RMSE','Testing_RMSE'],['MAE','Testing_MAE']]) {
    const v4 = Number(row4[key]), v20=Number(row20[key]);
    if (!Number.isFinite(v4) || !Number.isFinite(v20)) continue;
    const holder = el('div','chart-row');
    holder.append(el('span','chart-label',name));
    const track=el('div','bar-track');const max=Math.max(v4,v20,.000001)*1.05;
    track.append(bar(v4,max,'four'),bar(v20,max,'twenty'));
    holder.append(track);parent.append(holder);
  }
}
async function loadMetrics() {
  try {
    let baseline, evalRows;
    if (phpMode()) {
      const response = await fetchAPI('metrics.php');
      baseline = response.baseline; evalRows=response.evaluation;
    } else {
      [baseline,evalRows] = await Promise.all([fetchCSV(PATHS.baseline),fetchCSV(PATHS.evaluation)]);
    }
    drawMetrics(baseline || []);
    const data = (evalRows || [])[0];
    if (!data) throw new Error('CSV evaluasi kosong');
    set('rmse-number',number(data.Testing_RMSE,4));
    set('coverage-number', `${number(data.Coverage_Persen,2)}%`);
    set('rmse-caption','Testing · sampel 20%');
    set('coverage-caption','Prediksi valid · bukan akurasi');
    for (const [id,key,digits] of [
      ['train-count','Jumlah_Training',0],['test-count','Jumlah_Testing',0],
      ['pred-count','Jumlah_Prediksi_Testing',0],['train-rmse','Training_RMSE',4],
      ['train-mae','Training_MAE',4],['test-mae','Testing_MAE',4]
    ]) set(id,number(data[key],digits));
    return true;
  } catch(err) {
    console.error('Tidak dapat memuat hasil evaluasi:', err);
    $('#chart-rows').textContent='Berkas evaluasi belum tersedia.';
    return false;
  }
}

function drawGenres(rows) {
  const parent=$('#eda-genre-chart');parent.replaceChildren();
  const valid=rows.filter(r=>Number.isFinite(Number(r.jumlah_film)) && r.genre);
  if(!valid.length){parent.textContent='EDA genre belum tersedia.';return;}
  const max=Math.max(...valid.map(r=>Number(r.jumlah_film)),1);
  valid.slice(0,8).forEach(row=>{
    const item=el('div','eda-item');
    const barTrack=el('div','eda-track');
    const fill=el('div','eda-fill');fill.style.width=`${Math.max(0,Number(row.jumlah_film)/max*100)}%`;
    barTrack.append(fill);
    item.append(el('span','eda-item-name',row.genre),barTrack,el('span','eda-value',number(row.jumlah_film)));
    parent.append(item);
  });
}
function drawRatings(rows) {
  const parent=$('#eda-rating-chart');parent.replaceChildren();
  const valid=rows.filter(r=>Number.isFinite(Number(r.jumlah)) && Number.isFinite(Number(r.rating)));
  if(!valid.length){parent.textContent='Distribusi rating belum tersedia.';return;}
  const max=Math.max(...valid.map(r=>Number(r.jumlah)),1);
  valid.forEach(row=>{
    const wrap=el('div','rating-bar-wrapper');
    const barNode=el('div','rating-bar');
    barNode.style.height=`${Math.max(3,(Number(row.jumlah)/max)*128)}px`;
    barNode.title=`Rating ${row.rating}: ${number(row.jumlah)} penilaian`;
    wrap.append(barNode,el('span','rating-num',number(row.rating,1)));
    parent.append(wrap);
  });
}
async function loadEDA() {
  try{
    const data = phpMode() ? await fetchAPI('eda.php') : {
      genres: await fetchCSV(PATHS.genre), ratings: await fetchCSV(PATHS.ratings)
    };
    drawGenres(data.genres||[]);drawRatings(data.ratings||[]);
    return true;
  }catch(err){console.warn('Gagal memuat grafik EDA:',err);
    $('#eda-genre-chart').textContent='Hasil EDA belum tersedia.';
    $('#eda-rating-chart').textContent='Hasil EDA belum tersedia.';
    return false;
  }
}
let toastTimer;
function toast(message) {
  const box=$('#toast');box.textContent=message;box.hidden=false;
  clearTimeout(toastTimer);toastTimer=setTimeout(()=>box.hidden=true,4500);
}
function updateStatus(loaded) {
  set('source-status', loaded ? (state.source === 'postgresql' ? 'PostgreSQL aktif' : 'Mode CSV aktif') : 'Sebagian data belum ada');
  $('.status-dot').style.background = loaded ? 'var(--lime)' : '#e8a46a';
}
function bind() {
  $('#menu-toggle').addEventListener('click',()=>{
    const open=$('#primary-nav').classList.toggle('open');
    $('#menu-toggle').setAttribute('aria-expanded',String(open));
  });
  document.querySelectorAll('#primary-nav a').forEach(a=>a.addEventListener('click',()=>{
    $('#primary-nav').classList.remove('open');
    $('#menu-toggle').setAttribute('aria-expanded','false');
  }));
  $('#search').addEventListener('input',renderMovies);
  $('#sort-by').addEventListener('change',event=>{state.sort=event.target.value;renderMovies();});
  document.querySelectorAll('[data-genre]').forEach(button=>button.addEventListener('click',()=>{
    state.genre=button.dataset.genre;
    document.querySelectorAll('[data-genre]').forEach(b=>{
      const active=b===button;b.classList.toggle('active',active);b.setAttribute('aria-pressed',String(active));
    });
    renderMovies();
  }));
  $('#reset-filter').addEventListener('click',()=>{
    $('#search').value='';$('#sort-by').value='score';state.sort='score';
    document.querySelector('[data-genre="all"]').click();
  });
  const submitUser=async()=>{
    const val=Number($('#user-id').value);
    if(!Number.isSafeInteger(val)||val<1||val>2147483647) {toast('User ID harus bilangan bulat positif.');return;}
    const button=$('#user-load');button.disabled=true;
    state.user=val;const successful=await loadRecommendations();
    button.disabled=false;updateStatus(successful);
    if(!state.movies.length) toast(`Belum ada rekomendasi tersimpan untuk User ${val}. Coba User 1.`);
  };
  $('#user-load').addEventListener('click',submitUser);
  $('#user-id').addEventListener('keydown',event=>{if(event.key==='Enter')submitUser();});
}
async function main() {
  bind();
  const [rec,metrics]=await Promise.all([loadRecommendations(),loadMetrics(),loadEDA()]);
  updateStatus(rec && metrics);
}
main();
