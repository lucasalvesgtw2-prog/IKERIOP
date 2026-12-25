/* Ikeriop Studios: Ablauf der Seite. Keine Bibliotheken nötig.
   Alles hängt an einer Zahl: p = gescrollte Bildschirmhöhen auf der Bühne. */
'use strict';
{
const $ = (s, c = document) => c.querySelector(s), $$ = (s, c = document) => [...c.querySelectorAll(s)];
const clamp = (v, a = 0, b = 1) => Math.min(b, Math.max(a, v));
const span = (v, a, b) => clamp((v - a) / (b - a));
const mix = (a, b, t) => a + (b - a) * t;
const ease = t => t * t * (3 - 2 * t);

/* ---------- Drehbuch (Angaben in Bildschirmhöhen) ---------- */
const T = {
  alt: [[.55, 1.25], [1.6, 2.3], [2.65, 3.35]],   // 2026→2015, →2008, →1999
  fenster: [3.45, 4.15],                          // Hinweisfenster
  scheibe: [4.2, 5.05],                           // Glasscheibe fährt durch
  karte: [5.25, 5.95],                            // kleine Karte wächst
  flug: [5.5, 7.6],                               // Kamera
  klettern: [6.2, 7.7],
};
const EPOCHEN = [
  { jahr: 2026, text: 'Modern, schnell und auf jedem Gerät lesbar.', ziel: 0 },
  { jahr: 2015, text: 'Damals frisch. Heute sieht jede zweite Seite so aus.', ziel: 1.42 },
  { jahr: 2008, text: 'Glanz und Verläufe. Auf dem Handy viel zu klein.', ziel: 2.47 },
  { jahr: 1999, text: 'Tabellen, Kacheln und ein Besucherzähler.', ziel: 3.8 },
];
const BETRIEBE = [['Trattoria Fiorella', 'Italienisch'], ['Zum Goldenen Anker', 'Deutsch'], ['Sushi Kaori', 'Japanisch'], ['Brennwerk Burger', 'Burger'], ['Café Morgenlicht', 'Café'],
  ['Taverne Elia', 'Griechisch'], ['Nudelhaus Lotus', 'Asiatisch'], ['Bistro Achtzehn', 'Französisch'], ['Pizzeria Luna Rossa', 'Pizza']];

/* ---------- Ranglisten ---------- */
const listen = $$('.list').map(el => {
  el.innerHTML = [...BETRIEBE, ['Ihr Betrieb', 'Restaurant']].map(([n, a], i) => `<div class="${i === 9 ? 'me' : ''}"><b></b><span>${n}<small>${a}</small></span></div>`).join('');
  return [...el.children];
});
let rang = 0;
function setzeRang(r) {
  if (r === rang) return; rang = r;
  for (const zeilen of listen) zeilen.forEach((z, i) => {
    const pos = i === 9 ? r : i + 1 + (i + 1 >= r ? 1 : 0);
    z.style.transform = `translateY(calc(var(--rh) * ${pos - 1}))`; z.style.opacity = pos > 7 ? 0 : 1; z.firstChild.textContent = pos;
  });
  const txt = r > 10 ? 'Nicht mehr dabei' : 'Platz ' + r;
  $('#dock .rk b').textContent = txt;
  $('#card .st').textContent = r > 10 ? 'Beispiel. Ihr Betrieb: nicht mehr dabei' : `Beispiel. Ihr Betrieb: Platz ${r}`;
}

/* ---------- Bildfolgen (aus Blender gerendert) auf Canvas ---------- */
class Folge {
  constructor(canvas, ordner, breit, hoch, groesse) { this.g = groesse; this.c = canvas; this.x = canvas.getContext('2d'); this.o = ordner; this.n = { w: breit, t: hoch }; this.gezeigt = -1; this.lade = false; this.z = -1;
    this.s = canvas.cloneNode(); this.s.id = ''; this.s.className = 'fill scharf'; canvas.after(this.s); this.sx = this.s.getContext('2d'); }
  masse(B, H) {
    const satz = B / H < .85 ? 't' : 'w', d = Math.min(devicePixelRatio || 1, 2);
    if (satz !== this.satz) { this.satz = satz; this.b = []; this.m?.forEach(x => x.close?.()); this.m = new Map(); this.gezeigt = -1; this.zahl = this.n[satz]; if (this.lade) this.start(); }
    this.B = B; this.H = H;
    /* Leinwand nie größer als das Bild selbst: das Hochskalieren macht die Grafikkarte gratis */
    const [bw, bh] = this.g[satz], k = Math.min(d, 1 / Math.max(B / bw, H / bh));
    this.c.width = Math.round(B * k); this.c.height = Math.round(H * k); this.gezeigt = -1; this.weg(); this.z = -1;
  }
  /* Grob zuerst (jedes 8. Bild), dann verfeinern: Es ist sofort etwas da. */
  start() {
    this.lade = true; const satz = this.satz, reihe = [], da = new Set();
    for (const s of [8, 4, 2, 1]) for (let i = 0; i < this.zahl; i += s) if (!da.has(i)) { da.add(i); reihe.push(i); }
    const b = this.b; let k = 0;
    const eins = () => {
      if (satz !== this.satz || k >= reihe.length) return;
      const i = reihe[k++], url = `assets/${this.o}/${satz}/${String(i).padStart(3, '0')}.webp`, da = x => { b[i] = x; anstoss(); eins(); };
      /* Als Rohdaten laden: die entpackt der Browser nebenbei, ohne das Scrollen zu bremsen.
         Beim Öffnen per Doppelklick (file://) geht das nicht, dann als normales Bild. */
      const alsBild = () => { const im = new Image(); im.onload = () => da(im); im.onerror = eins; im.src = url; };
      if (location.protocol === 'file:') alsBild(); else fetch(url).then(a => a.ok ? a.blob() : Promise.reject()).then(da, alsBild);
    };
    for (let i = 0; i < 4; i++) eins();
  }
  weg() { this.hz = -1; const t = this.s.style; t.transition = 'none'; t.opacity = 0; t.visibility = 'hidden'; }
  /* Steht das Bild still, blendet die Version in voller Auflösung darüber. */
  scharf() {
    const z = this.z, satz = this.satz; if (z < 0 || this.hz === z || navigator.connection?.saveData) return; this.hz = z;
    const im = new Image(); im.src = `assets/${this.o}/${satz}2/${String(z).padStart(3, '0')}.webp`;
    im.decode().then(() => {
      if (this.z !== z || this.hz !== z || this.satz !== satz) return;
      const s0 = Math.max(this.B / im.naturalWidth, this.H / im.naturalHeight), k = Math.min(devicePixelRatio || 1, 1 / s0), W = Math.round(this.B * k), H = Math.round(this.H * k);
      if (this.s.width !== W || this.s.height !== H) { this.s.width = W; this.s.height = H; }
      const w = im.naturalWidth * s0 * k, h = im.naturalHeight * s0 * k; this.sx.imageSmoothingQuality = 'high'; this.sx.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
      this.s.style.visibility = 'visible'; this.s.style.transition = 'opacity .25s'; this.s.style.opacity = 1;
    }, () => {});
  }
  /* Nur Bilder rund um die aktuelle Stelle entpackt halten: schont den Speicher auf dem Handy. */
  vorrat(z) {
    const m = this.m, b = this.b, n = 6; this.holt ??= new Set();
    for (const [i, x] of m) if (Math.abs(i - z) > n + 3 && m.size > 2) { x.close(); m.delete(i); }
    for (let d = 0; d <= n; d++) for (const i of d ? [z + d, z - d] : [z]) {
      if (!b[i] || m.has(i) || this.holt.has(b[i]) || this.holt.size > 3) continue;
      const im = b[i]; this.holt.add(im);
      createImageBitmap(im).then(x => { this.holt.delete(im); if (b !== this.b) return x.close(); m.set(i, x); this.gezeigt = -1; anstoss(); }, () => this.holt.delete(im));
    }
  }
  zeichne(t) {
    if (!this.b) return; const z = Math.round(clamp(t) * (this.zahl - 1)); if (z !== this.z) { this.z = z; this.weg(); } this.vorrat(z);
    /* Nächstliegendes Bild nehmen, das schon entpackt ist */
    let i = -1; for (let d = 0; d < this.zahl && i < 0; d++) i = this.m.has(z - d) ? z - d : this.m.has(z + d) ? z + d : -1;
    if (i < 0 || i === this.gezeigt) return; this.gezeigt = i;
    const im = this.m.get(i), { width: W, height: H } = this.c, s = Math.max(W / im.width, H / im.height), w = im.width * s, h = im.height * s;
    this.x.drawImage(im, (W - w) / 2, (H - h) / 2, w, h);
    /* Das Standbild darunter wird nicht mehr gebraucht */
    if (!this.frei) { this.frei = true; const v = this.c.previousElementSibling; if (v?.tagName === 'PICTURE') v.style.visibility = 'hidden'; }
  }
}
const glas = new Folge($('#cGlas'), 'glas', 24, 20, { w: [1600, 1000], t: [840, 1575] }), stadt = new Folge($('#cStadt'), 'stadt', 48, 40, { w: [1520, 950], t: [840, 1587] });

/* ---------- Stecknadeln folgen der 3D-Kamera ---------- */
const NADELN = ['Ihr Betrieb', 'Trattoria Fiorella', 'Sushi Kaori', 'Taverne Elia', 'Brennwerk Burger', 'Zum Goldenen Anker', 'Bistro Achtzehn'];
$('#pins').innerHTML = NADELN.map((n, i) => `<div class="pin${i ? '' : ' me'}"><span>${n}</span></div>`).join('');
const pins = $$('.pin');
const SPUR = /*SPUR*/{"w":[[[0.586,0.448],[0.499,0.338],[0.668,0.298],[0.686,0.538],[0.505,0.588],[0.605,0.168],[0.786,0.388]],[[0.611,0.448],[0.524,0.338],[0.693,0.298],[0.712,0.538],[0.53,0.588],[0.63,0.168],[0.811,0.388]],[[0.611,0.448],[0.524,0.338],[0.693,0.298],[0.712,0.538],[0.53,0.588],[0.63,0.168],[0.812,0.388]],[[0.611,0.448],[0.524,0.338],[0.693,0.297],[0.712,0.537],[0.531,0.588],[0.63,0.167],[0.812,0.387]],[[0.612,0.447],[0.524,0.337],[0.693,0.296],[0.713,0.537],[0.531,0.588],[0.63,0.166],[0.813,0.386]],[[0.612,0.447],[0.524,0.337],[0.694,0.294],[0.714,0.536],[0.532,0.588],[0.63,0.165],[0.814,0.384]],[[0.613,0.445],[0.524,0.336],[0.695,0.292],[0.716,0.534],[0.532,0.588],[0.63,0.162],[0.815,0.381]],[[0.614,0.444],[0.524,0.334],[0.695,0.289],[0.718,0.532],[0.534,0.589],[0.63,0.159],[0.818,0.377]],[[0.616,0.442],[0.524,0.333],[0.697,0.285],[0.721,0.53],[0.535,0.589],[0.63,0.155],[0.82,0.372]],[[0.617,0.44],[0.524,0.331],[0.698,0.28],[0.724,0.527],[0.537,0.589],[0.63,0.151],[0.823,0.366]],[[0.619,0.437],[0.524,0.329],[0.699,0.275],[0.728,0.523],[0.538,0.59],[0.63,0.146],[0.827,0.359]],[[0.621,0.434],[0.524,0.326],[0.701,0.268],[0.733,0.519],[0.541,0.591],[0.629,0.14],[0.832,0.351]],[[0.624,0.431],[0.524,0.324],[0.703,0.261],[0.738,0.514],[0.543,0.592],[0.629,0.134],[0.836,0.341]],[[0.626,0.428],[0.523,0.321],[0.705,0.253],[0.745,0.509],[0.546,0.593],[0.628,0.127],[0.842,0.331]],[[0.629,0.425],[0.523,0.319],[0.707,0.245],[0.751,0.504],[0.549,0.595],[0.627,0.12],[0.848,0.32]],[[0.632,0.421],[0.522,0.317],[0.709,0.237],[0.758,0.498],[0.552,0.597],[0.625,0.113],[0.854,0.308]],[[0.635,0.418],[0.521,0.315],[0.711,0.228],[0.766,0.491],[0.555,0.6],[0.624,0.106],[0.861,0.296]],[[0.638,0.415],[0.519,0.314],[0.713,0.22],[0.775,0.485],[0.559,0.604],[0.622,0.1],[0.868,0.283]],[[0.642,0.412],[0.517,0.313],[0.715,0.211],[0.784,0.478],[0.562,0.608],[0.619,0.094],[0.875,0.27]],[[0.645,0.409],[0.514,0.313],[0.717,0.203],[0.793,0.471],[0.566,0.613],[0.616,0.089],[0.882,0.256]],[[0.648,0.407],[0.511,0.314],[0.718,0.196],[0.803,0.464],[0.569,0.618],[0.613,0.085],[0.89,0.243]],[[0.651,0.406],[0.507,0.315],[0.72,0.189],[0.814,0.457],[0.572,0.625],[0.609,0.082],[0.898,0.231]],[[0.654,0.405],[0.502,0.318],[0.721,0.183],[0.825,0.451],[0.576,0.632],[0.604,0.08],[0.906,0.218]],[[0.657,0.404],[0.496,0.321],[0.722,0.177],[0.837,0.444],[0.579,0.641],[0.598,0.079],[0.914,0.207]],[[0.659,0.405],[0.489,0.325],[0.722,0.173],[0.849,0.438],[0.581,0.651],[0.592,0.079],[0.922,0.196]],[[0.662,0.406],[0.481,0.33],[0.722,0.17],[0.862,0.433],[0.584,0.662],[0.585,0.08],[0.93,0.186]],[[0.663,0.408],[0.471,0.336],[0.722,0.167],[0.876,0.428],[0.586,0.675],[0.577,0.082],[0.939,0.178]],[[0.665,0.41],[0.46,0.342],[0.721,0.165],[0.89,0.423],[0.587,0.688],[0.569,0.085],[0.948,0.17]],[[0.666,0.413],[0.448,0.349],[0.72,0.165],[0.905,0.419],[0.588,0.704],[0.559,0.088],[0.956,0.163]],[[0.667,0.417],[0.433,0.356],[0.719,0.164],[0.921,0.415],[0.589,0.72],[0.548,0.093],[0.965,0.158]],[[0.667,0.421],[0.417,0.364],[0.717,0.165],[0.937,0.412],[0.588,0.739],[0.537,0.097],[0.974,0.153]],[[0.667,0.426],[0.398,0.371],[0.714,0.166],[0.955,0.409],[0.587,0.759],[0.524,0.102],[0.983,0.149]],[[0.666,0.43],[0.378,0.379],[0.712,0.167],[0.972,0.406],[0.585,0.781],[0.511,0.108],[0.992,0.146]],[[0.665,0.435],[0.355,0.387],[0.708,0.168],[0.991,0.404],[0.582,0.805],[0.496,0.113],[1.001,0.144]],[[0.663,0.441],[0.33,0.395],[0.705,0.17],[1.01,0.402],[0.578,0.831],[0.482,0.118],[1.01,0.143]],[[0.667,0.438],[0.311,0.394],[0.706,0.166],[1.033,0.393],[0.582,0.845],[0.472,0.118],[1.022,0.137]],[[0.671,0.434],[0.293,0.393],[0.707,0.162],[1.056,0.383],[0.587,0.858],[0.462,0.117],[1.033,0.131]],[[0.675,0.43],[0.274,0.391],[0.707,0.159],[1.078,0.374],[0.591,0.871],[0.453,0.117],[1.044,0.126]],[[0.678,0.427],[0.256,0.389],[0.708,0.156],[1.099,0.365],[0.595,0.884],[0.444,0.116],[1.053,0.122]],[[0.68,0.424],[0.238,0.387],[0.708,0.153],[1.118,0.358],[0.598,0.897],[0.436,0.116],[1.061,0.119]],[[0.683,0.421],[0.223,0.385],[0.708,0.151],[1.134,0.352],[0.601,0.909],[0.429,0.115],[1.068,0.116]],[[0.684,0.418],[0.209,0.384],[0.708,0.149],[1.147,0.347],[0.603,0.919],[0.423,0.115],[1.074,0.114]],[[0.686,0.417],[0.199,0.382],[0.708,0.148],[1.158,0.343],[0.605,0.928],[0.418,0.115],[1.079,0.113]],[[0.686,0.415],[0.191,0.381],[0.708,0.147],[1.165,0.34],[0.606,0.934],[0.415,0.115],[1.082,0.112]],[[0.687,0.414],[0.185,0.381],[0.708,0.146],[1.17,0.338],[0.607,0.938],[0.412,0.114],[1.084,0.111]],[[0.687,0.414],[0.183,0.38],[0.708,0.146],[1.173,0.337],[0.608,0.941],[0.411,0.114],[1.085,0.111]],[[0.688,0.414],[0.182,0.38],[0.708,0.146],[1.174,0.337],[0.608,0.941],[0.411,0.114],[1.085,0.111]],[[0.688,0.414],[0.181,0.38],[0.708,0.146],[1.174,0.337],[0.608,0.942],[0.411,0.114],[1.085,0.111]]],"t":[[[0.761,0.448],[0.498,0.338],[1.007,0.298],[1.064,0.538],[0.517,0.588],[0.818,0.168],[1.366,0.388]],[[0.836,0.448],[0.573,0.338],[1.083,0.298],[1.139,0.538],[0.592,0.588],[0.894,0.168],[1.441,0.388]],[[0.836,0.448],[0.573,0.338],[1.082,0.297],[1.139,0.537],[0.592,0.588],[0.893,0.168],[1.441,0.387]],[[0.835,0.447],[0.571,0.337],[1.081,0.296],[1.14,0.536],[0.591,0.587],[0.891,0.167],[1.442,0.386]],[[0.834,0.446],[0.568,0.336],[1.08,0.294],[1.141,0.535],[0.59,0.587],[0.888,0.164],[1.442,0.383]],[[0.832,0.444],[0.564,0.334],[1.077,0.29],[1.141,0.532],[0.588,0.586],[0.883,0.161],[1.442,0.379]],[[0.83,0.44],[0.557,0.331],[1.074,0.285],[1.143,0.528],[0.586,0.585],[0.877,0.156],[1.443,0.373]],[[0.826,0.436],[0.549,0.327],[1.069,0.279],[1.145,0.524],[0.583,0.584],[0.867,0.15],[1.444,0.365]],[[0.822,0.432],[0.538,0.323],[1.063,0.271],[1.147,0.518],[0.579,0.583],[0.856,0.142],[1.446,0.355]],[[0.816,0.426],[0.525,0.318],[1.056,0.261],[1.15,0.51],[0.574,0.581],[0.841,0.134],[1.447,0.344]],[[0.81,0.42],[0.509,0.313],[1.047,0.25],[1.154,0.502],[0.568,0.579],[0.824,0.124],[1.448,0.33]],[[0.802,0.412],[0.491,0.307],[1.036,0.238],[1.158,0.492],[0.561,0.577],[0.803,0.113],[1.449,0.315]],[[0.793,0.405],[0.47,0.301],[1.024,0.226],[1.162,0.482],[0.553,0.576],[0.78,0.102],[1.449,0.298]],[[0.782,0.397],[0.446,0.295],[1.009,0.212],[1.167,0.47],[0.544,0.575],[0.753,0.091],[1.449,0.28]],[[0.771,0.389],[0.418,0.29],[0.993,0.199],[1.172,0.458],[0.534,0.574],[0.723,0.081],[1.448,0.261]],[[0.758,0.381],[0.388,0.285],[0.974,0.185],[1.178,0.446],[0.523,0.573],[0.69,0.071],[1.447,0.242]],[[0.744,0.374],[0.354,0.281],[0.954,0.172],[1.185,0.433],[0.511,0.574],[0.654,0.062],[1.445,0.222]],[[0.728,0.367],[0.317,0.278],[0.932,0.16],[1.192,0.42],[0.497,0.575],[0.615,0.054],[1.443,0.203]],[[0.712,0.361],[0.277,0.276],[0.908,0.149],[1.201,0.407],[0.483,0.577],[0.573,0.048],[1.44,0.185]],[[0.694,0.356],[0.233,0.276],[0.883,0.139],[1.211,0.395],[0.468,0.581],[0.528,0.043],[1.437,0.168]],[[0.676,0.352],[0.185,0.276],[0.856,0.13],[1.222,0.383],[0.452,0.585],[0.481,0.04],[1.433,0.152]],[[0.656,0.349],[0.133,0.278],[0.828,0.123],[1.235,0.372],[0.435,0.591],[0.43,0.039],[1.43,0.138]],[[0.636,0.346],[0.077,0.281],[0.799,0.118],[1.25,0.362],[0.418,0.598],[0.378,0.039],[1.427,0.125]],[[0.615,0.345],[0.017,0.284],[0.769,0.114],[1.268,0.352],[0.399,0.607],[0.323,0.041],[1.425,0.115]],[[0.594,0.345],[-0.047,0.289],[0.739,0.112],[1.288,0.344],[0.38,0.616],[0.266,0.044],[1.423,0.106]],[[0.572,0.346],[-0.116,0.294],[0.709,0.11],[1.31,0.337],[0.36,0.627],[0.207,0.048],[1.422,0.099]],[[0.55,0.347],[-0.188,0.299],[0.678,0.11],[1.335,0.33],[0.34,0.639],[0.147,0.052],[1.423,0.094]],[[0.528,0.349],[-0.265,0.305],[0.648,0.11],[1.363,0.324],[0.319,0.653],[0.087,0.057],[1.425,0.09]],[[0.507,0.351],[-0.343,0.311],[0.619,0.111],[1.392,0.319],[0.297,0.667],[0.028,0.062],[1.427,0.087]],[[0.5,0.347],[-0.406,0.31],[0.602,0.108],[1.433,0.309],[0.296,0.672],[-0.018,0.064],[1.439,0.081]],[[0.5,0.341],[-0.459,0.307],[0.592,0.104],[1.477,0.297],[0.303,0.673],[-0.056,0.063],[1.454,0.075]],[[0.5,0.335],[-0.51,0.304],[0.582,0.101],[1.519,0.287],[0.311,0.674],[-0.091,0.063],[1.468,0.07]],[[0.5,0.331],[-0.557,0.301],[0.573,0.098],[1.556,0.279],[0.318,0.674],[-0.122,0.063],[1.48,0.067]],[[0.5,0.327],[-0.597,0.298],[0.566,0.096],[1.587,0.272],[0.325,0.675],[-0.148,0.063],[1.49,0.064]],[[0.5,0.324],[-0.63,0.296],[0.56,0.095],[1.612,0.266],[0.33,0.676],[-0.169,0.063],[1.498,0.062]],[[0.5,0.321],[-0.654,0.295],[0.555,0.094],[1.631,0.262],[0.335,0.676],[-0.184,0.063],[1.503,0.061]],[[0.5,0.32],[-0.67,0.294],[0.552,0.093],[1.643,0.26],[0.337,0.676],[-0.194,0.063],[1.507,0.06]],[[0.5,0.319],[-0.679,0.293],[0.551,0.093],[1.65,0.258],[0.339,0.676],[-0.2,0.063],[1.509,0.06]],[[0.5,0.319],[-0.683,0.293],[0.55,0.092],[1.653,0.258],[0.34,0.676],[-0.202,0.063],[1.51,0.06]],[[0.5,0.319],[-0.683,0.293],[0.55,0.092],[1.653,0.258],[0.34,0.676],[-0.202,0.063],[1.51,0.059]]]}/*ENDE*/;
function setzeNadeln(t, sicht) {
  const spur = SPUR[stadt.satz]; if (!spur.length) return;
  const f = clamp(t) * (spur.length - 1), a = spur[Math.floor(f)], b = spur[Math.ceil(f)], r = f % 1;
  const [bw, bh] = stadt.g[stadt.satz], s = Math.max(B / bw, H / bh), ox = (B - bw * s) / 2, oy = (H - bh * s) / 2;
  pins.forEach((p, i) => {
    const x = mix(a[i][0], b[i][0], r) * bw * s + ox, y = mix(a[i][1], b[i][1], r) * bh * s + oy;
    p.style.transform = `translate3d(${x.toFixed(1)}px,${y.toFixed(1)}px,0) scale(${i ? 1 : mix(.75, 1, t).toFixed(3)})`;
    p.style.opacity = i ? sicht * (1 - span(t, .72, .95)) * span(y, 105, 150) : sicht;
  });
}

/* ---------- Epochen: gleiche Bausteine, andere Zeit ---------- */
const buehne = $('#stage'), reise = $('#reise'), ebenen = ['e26', 'e15', 'e08', 'e99'].map(id => {
  const el = $('#' + id); return { el, bg: $('.bg', el), fix: $('.fix', el), m: Object.fromEntries($$('[data-m]', el).map(x => [x.dataset.m, { el: x }])), f: $$('[data-f]', el) };
});
{ let d = ''; for (let i = 0; i < 32; i++) { const w = i * Math.PI / 16, r = i % 2 ? 40 : 50; d += (i ? 'L' : 'M') + (r * Math.sin(w)).toFixed(1) + ' ' + (-r * Math.cos(w)).toFixed(1); } $('#starp').setAttribute('d', d + 'Z'); }
const FOLGE = ['nav', 'logo', 'h1', 'p', 'b1', 'b2'];
let B = 0, H = 0;
function messen() {
  B = buehne.clientWidth; H = buehne.clientHeight;
  for (const e of ebenen) {
    e.s = 1;
    if (e.fix) { const w = +e.fix.dataset.w; e.s = Math.min(1.15, (B - (B < 760 ? 12 : 48)) / w); if (H < 760 && B > 760) e.s = Math.min(e.s, (H - 40) / 700); e.fix.style.transform = `scale(${e.s}) translateX(-50%)`; }
    for (const k in e.m) { const x = e.m[k]; x.el.style.transform = ''; x.el.style.opacity = ''; }
  }
  const o = buehne.getBoundingClientRect(), i0 = $('#e26 .inner').getBoundingClientRect();
  ebenen.forEach((e, n) => { for (const k in e.m) { const r = e.m[k].el.getBoundingClientRect(), q = n ? o : i0; e.m[k].r = r.width ? { x: r.left - q.left, y: r.top - q.top, w: r.width, h: r.height } : null; } });
  glas.masse(B, H); stadt.masse(B, H);
}
function ruhe(e, zeige) {
  e.el.classList.toggle('on', zeige); if (!zeige) return;
  e.bg.style.opacity = ''; for (const k in e.m) { e.m[k].el.style.transform = ''; e.m[k].el.style.opacity = ''; }
  for (const x of e.f) { x.style.opacity = ''; x.style.translate = ''; }
}
function verwandle(a, b, t) {
  a.el.classList.add('on'); b.el.classList.add('on');
  b.bg.style.opacity = ease(span(t, .12, .72));
  a.f.forEach((x, i) => { const l = ease(span(t, .02 * i, .3 + .02 * i)); x.style.opacity = 1 - l; });
  b.f.forEach((x, i) => { const v = Math.min(.03 * i, .4), l = ease(span(t, .42 + v, .62 + v)); x.style.opacity = l; x.style.translate = `0 ${(1 - l) * 26}px`; });
  FOLGE.forEach((k, i) => {
    const l = span(t, .03 + i * .045, .68 + i * .06), e = ease(l), ra = a.m[k].r, rb = b.m[k].r, ea = a.m[k].el.style, eb = b.m[k].el.style;
    const aus = 1 - ease(span(l, .42, .6)), ein = ease(span(l, .4, .58));
    ea.opacity = aus; eb.opacity = ein;
    if (!ra || !rb) return;
    const x = mix(ra.x, rb.x, e), y = mix(ra.y, rb.y, e);
    ea.transform = `translate3d(${(x - ra.x) / a.s}px,${(y - ra.y) / a.s}px,0) scale(${mix(1, rb.w / ra.w, e)},${mix(1, rb.h / ra.h, e)})`;
    eb.transform = `translate3d(${(x - rb.x) / b.s}px,${(y - rb.y) / b.s}px,0) scale(${mix(ra.w / rb.w, 1, e)},${mix(ra.h / rb.h, 1, e)})`;
  });
}

/* ---------- Leiste ---------- */
const jahrEl = $('#year'), capEl = $('#cap'), dock = $('#dock'), karte = $('#card'), city = $('#city'), panel = $('#panel'), dlg = $('#dlg'), pane = $('#pane'), kopf = $('#top'), e26 = $('#e26'), innen = $('#e26 .inner');
$('#ticks').innerHTML = EPOCHEN.map((e, i) => `<button type="button" data-i="${i}">${e.jahr}</button>`).join('');
const ticks = $$('#ticks button');
const springe = z => scrollTo({ top: reise.offsetTop + z * H, behavior: 'smooth' });
$('#ticks').onclick = e => { const i = e.target.dataset.i; if (i) springe(EPOCHEN[i].ziel); };
$('#fixit').onclick = () => live ? springe(5.15) : $('#city').scrollIntoView();

/* ---------- Ein Bild der Reise ---------- */
let maus = 0, mausZ = 0;
function zeige(p) {
  // Epochen
  const n = T.alt.findIndex(([a, b]) => p < b), i = n < 0 ? 3 : n, t = n < 0 ? 0 : span(p, ...T.alt[n]);
  const wisch = span(p, ...T.scheibe), w = ease(wisch);
  if (p < T.scheibe[0]) {
    e26.style.zIndex = ''; e26.style.transform = innen.style.transform = '';
    ebenen.forEach((e, k) => { if (k !== i && !(t > 0 && k === i + 1)) ruhe(e, false); });
    if (t > 0 && t < 1) verwandle(ebenen[i], ebenen[i + 1], t); else ruhe(ebenen[i], true);
  } else { // Scheibe: moderne Seite liegt wieder oben und wird freigezogen
    ruhe(ebenen[0], true); ruhe(ebenen[1], false); ruhe(ebenen[2], false); ruhe(ebenen[3], wisch < 1);
    e26.style.zIndex = 7; const x = -(1 - w) * B;
    e26.style.transform = `translate3d(${x}px,0,0)`; innen.style.transform = `translate3d(${-x}px,0,0)`;
  }
  pane.style.visibility = wisch > 0 && wisch < 1 ? 'visible' : 'hidden'; pane.style.transform = `translate3d(${mix(-40, B + 40, w)}px,0,0)`;
  dlg.classList.toggle('on', p > T.fenster[0] && wisch < .5 && p < T.scheibe[0] + .4);
  dlg.style.opacity = 1 - span(wisch, .15, .4);

  // Parallaxe im Glas: gerenderte 3D-Drehung, Text zieht langsamer
  if (p < 1.3 || p > T.scheibe[0]) glas.zeichne((p < 2 ? ease(span(p, 0, 1.1)) * .55 : mix(.45, 1, span(p, T.scheibe[0], T.karte[1]))) + maus * .09);

  // Jahr und Rang
  let jahr = EPOCHEN[i].jahr; if (t > 0) jahr = Math.round(mix(EPOCHEN[i].jahr, EPOCHEN[i + 1].jahr, ease(span(t, .1, .8))));
  if (wisch > 0) jahr = Math.round(mix(1999, 2026, w));
  if (jahrEl.textContent != jahr) jahrEl.textContent = jahr;
  const ep = wisch > .5 ? 0 : t > .5 ? i + 1 : i; if (capEl.dataset.e != ep) { capEl.dataset.e = ep; capEl.textContent = EPOCHEN[ep].text; ticks.forEach((b, k) => b.setAttribute('aria-current', k === ep)); }
  const steig = span(p, ...T.klettern);
  setzeRang(p >= T.klettern[0] ? Math.round(mix(7.4, 1, steig)) : p >= T.alt[2][0] + .3 ? 12 : [1, 4, 9][ep]);

  // Karte wächst zur Stadt
  const g = span(p, ...T.karte), ge = ease(g), an = g > 0;
  city.classList.toggle('on', an);
  dock.style.opacity = 1 - span(g, 0, .3); dock.style.visibility = g > .3 ? 'hidden' : 'visible';
  karte.style.opacity = 1 - span(g, .05, .3); karte.style.visibility = g > .3 ? 'hidden' : 'visible';
  if (an) {
    const q = start || { l: B * .4, r: B * .2, o: H * .6, u: 60 };
    city.style.clipPath = g < 1 ? `inset(${q.o * (1 - ge)}px ${q.r * (1 - ge)}px ${q.u * (1 - ge)}px ${q.l * (1 - ge)}px round ${24 * (1 - ge)}px)` : '';
    const f = span(p, ...T.flug); stadt.zeichne(f); setzeNadeln(f, span(g, .6, 1));
    const z = ease(span(p, 5.9, 6.3)); panel.style.opacity = z; panel.style.translate = `0 ${(1 - z) * 50}px`;
  }
  kopf.classList.toggle('on', g >= 1);
}

/* ---------- Schleife: läuft nur, wenn sich etwas bewegt ---------- */
let live = false, ist = -1, soll = 0, start = null, laeuft = false, letzte = 0, gezeigt = -1;
const schweber = $$('[data-p]');
function lies() { soll = clamp((scrollY - reise.offsetTop) / H, 0, 8.5); }
function bild(z) {
  const dt = Math.min(64, z - letzte || 16); letzte = z;
  if (ist < 0 || Math.abs(soll - ist) > 2.5) ist = soll; else ist += (soll - ist) * (1 - Math.exp(-dt / 90));
  if (Math.abs(soll - ist) < .0006) ist = soll;
  maus += (mausZ - maus) * (1 - Math.exp(-dt / 220)); if (Math.abs(mausZ - maus) < .002) maus = mausZ;
  if (scrollY < reise.offsetTop + reise.offsetHeight || gezeigt !== ist) { gezeigt = ist; zeige(ist); }
  for (const s of schweber) { const r = s.parentElement.getBoundingClientRect(); if (r.bottom > -200 && r.top < H + 200) s.style.translate = `0 ${(r.top * -s.dataset.p).toFixed(1)}px`; }
  if (ist !== soll || maus !== mausZ) requestAnimationFrame(bild);
  else { laeuft = false; clearTimeout(pause); pause = setTimeout(() => { if (scrollY < reise.offsetTop + reise.offsetHeight) (city.classList.contains('on') ? stadt : glas).scharf(); }, 110); }
}
let pause;
function anstoss() { if (live && !laeuft) { laeuft = true; letzte = 0; requestAnimationFrame(bild); } }

function aufbau() {
  messen();
  const von = karte.offsetParent !== null ? karte : $('#dock .rk'), r = von.getBoundingClientRect(), o = buehne.getBoundingClientRect();
  start = r.width ? { l: r.left - o.left, r: o.right - r.right, o: r.top - o.top, u: o.bottom - r.bottom } : null;
  ist = -1; lies(); anstoss();
}
if (!matchMedia('(prefers-reduced-motion: reduce)').matches) {
  live = true; document.documentElement.classList.add('live');
  addEventListener('scroll', () => { lies(); anstoss(); }, { passive: true });
  /* Auf dem Handy ändert sich beim Scrollen nur die Höhe der Adressleiste: dann nichts neu bauen. */
  let bw = innerWidth, bh = innerHeight, uhr;
  addEventListener('resize', () => { if (innerWidth === bw && Math.abs(innerHeight - bh) < 140 && matchMedia('(pointer: coarse)').matches) return; bw = innerWidth; bh = innerHeight; clearTimeout(uhr); uhr = setTimeout(aufbau, 120); });
  if (matchMedia('(pointer: fine)').matches) addEventListener('pointermove', e => { mausZ = e.clientX / innerWidth - .5; if (ist < 1 || ist > 4.2 && ist < 6) anstoss(); }, { passive: true });
  aufbau(); (document.fonts?.ready || Promise.resolve()).then(aufbau);
  addEventListener('load', () => { glas.start(); setTimeout(() => stadt.start(), 900); });
} else {
  /* Ohne Bewegung: alle Epochen untereinander, Stadt als Standbild */
  const still = () => { messen(); B = city.clientWidth; H = city.clientHeight; stadt.masse(B, H); setzeNadeln(1, 1); };
  setzeRang(1); still(); $('#cGlas').remove(); $('#cStadt').remove(); addEventListener('resize', still);
}

/* ---------- Anfrage: öffnet das E-Mail-Programm, sendet selbst nichts ---------- */
$('#form').onsubmit = e => {
  e.preventDefault(); const u = $('#url').value.trim(), m = $('#msg').value.trim();
  const text = `Hallo Ikeriop Studios,\n\nbitte sehen Sie sich meine Website an: ${u}\n${m ? `\nDas stört mich am meisten:\n${m}\n` : ''}\nViele Grüße`;
  location.href = `mailto:contact@ikeriop.com?subject=${encodeURIComponent('Website prüfen: ' + u)}&body=${encodeURIComponent(text)}`;
  $('#ok').textContent = 'Kein E-Mail-Programm aufgegangen? Schreiben Sie uns direkt an contact@ikeriop.com.';
};
$('#yr').textContent = new Date().getFullYear();
}
