/* NM Heating & Plumbing. No libraries. Sections: settings, sounds, hero tap,
   noise picker, ceiling stains, jobs picture, map, text builder, mobile bar. */
(() => {
  const S = window.SITE, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const IMG = window.IMG || {};                       // filled in by the one-file preview
  const src = n => IMG[n] || `assets/img/${n}.webp`;

  /* ---- settings ---- */
  $('#previewBar').hidden = !S.previewBar;
  $$('[data-tel]').forEach(a => {
    a.href = 'tel:' + S.phoneIntl;
    a.innerHTML = a.innerHTML.replace('087 681 1414', S.phoneDisplay);
  });
  if (S.hours) { $('#hours').textContent = S.hours; $('#hours').hidden = false; }
  if (S.rgiNumber) { $('#rgi').textContent = ` Ours is RGI ${S.rgiNumber}.`; $('#rgi').hidden = false; }
  const extras = [S.insured && 'Fully insured', S.freeQuotes && 'Free quotes'].filter(Boolean).join(' · ');
  if (extras) { $('#extras').textContent = extras; $('#extras').hidden = false; }

  /* ---- sounds: all made in the browser, no audio files ---- */
  let ac, out;
  const audio = () => {
    if (!ac) {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      out = ac.createGain(); out.gain.value = .55;
      const wet = ac.createConvolver(), n = ac.sampleRate * .9, buf = ac.createBuffer(2, n, ac.sampleRate);
      for (let c = 0; c < 2; c++) { const d = buf.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3.2; }
      wet.buffer = buf; const wg = ac.createGain(); wg.gain.value = .32;       // a small tiled bathroom
      const comp = ac.createDynamicsCompressor();
      out.connect(comp); out.connect(wet); wet.connect(wg); wg.connect(comp); comp.connect(ac.destination);
    }
    if (ac.state === 'suspended') ac.resume();
    return ac.currentTime + .04;
  };
  let bus;
  const env = (t, a, d, v) => { const g = ac.createGain(); g.gain.setValueAtTime(.0001, t); g.gain.exponentialRampToValueAtTime(v, t + a); g.gain.exponentialRampToValueAtTime(.0001, t + a + d); g.connect(bus); return g; };
  const tone = (t, f0, f1, a, d, v, type = 'sine') => { const o = ac.createOscillator(); o.type = type; o.frequency.setValueAtTime(f0, t); o.frequency.exponentialRampToValueAtTime(f1, t + a + d * .7); o.connect(env(t, a, d, v)); o.start(t); o.stop(t + a + d + .05); };
  const noise = (t, len, type, freq, q, g) => { const b = ac.createBuffer(1, ac.sampleRate * len, ac.sampleRate), d = b.getChannelData(0); for (let i = 0; i < d.length; i++) d[i] = Math.random() * 2 - 1; const s = ac.createBufferSource(), f = ac.createBiquadFilter(); s.buffer = b; f.type = type; f.frequency.value = freq; f.Q.value = q; s.connect(f); f.connect(g); s.start(t); return f; };
  const plink = (t, v = .5) => { const f = 620 + Math.random() * 90; tone(t, f, f * 2.3, .004, .1, v); tone(t + .012, f * 2, f * 3.1, .003, .05, v * .35); };
  const SOUND = {
    drip: t => { plink(t); plink(t + .75); plink(t + 1.5); return 2.2; },
    glug: t => { for (let i = 0; i < 9; i++) { const at = t + i * .24 + Math.random() * .07, f = 95 + Math.random() * 90; tone(at, f, f * 2.1, .02, .15, .75); tone(at + .03, f * 2.6, f * 4, .01, .06, .16); } return 2.5; },
    bang: t => { for (let i = 0; i < 3; i++) { const at = t + i * .62; [[172, .5], [397, .34], [611, .22], [1103, .14], [1720, .07]].forEach(([f, v]) => tone(at, f, f * .985, .002, .42, v, 'triangle')); noise(at, .12, 'lowpass', 900, .7, env(at, .001, .1, .95)); tone(at, 105, 48, .002, .2, .9); } return 2.1; },
    rumble: t => { const g = env(t, .5, 2.2, 1.1), lf = ac.createOscillator(), lg = ac.createGain(), am = ac.createGain(); am.gain.value = .6; lf.frequency.value = 12; lg.gain.value = .4; lf.connect(lg); lg.connect(am.gain); am.connect(g); noise(t, 2.8, 'lowpass', 170, 2.5, am); lf.start(t); lf.stop(t + 2.8); tone(t, 56, 62, .4, 2.2, .5, 'triangle'); for (let i = 0; i < 16; i++) { const f = 130 + Math.random() * 130; tone(t + .4 + Math.random() * 1.9, f, f * 1.5, .008, .06, .16); } return 2.8; },
    hiss: t => { const f = noise(t, 2.8, 'bandpass', 5200, .8, env(t, .15, 2.4, .32)); f.frequency.linearRampToValueAtTime(6600, t + 2.5); noise(t, 2.8, 'highpass', 8000, .5, env(t, .2, 2.3, .08)); return 2.6; },
    click: t => { const c = (at, v) => { noise(at, .02, 'highpass', 2200, 1, env(at, .001, .014, v)); tone(at, 1900, 1100, .001, .02, v * .4, 'square'); tone(at, 210, 120, .001, .05, v * .6); }; c(t, .9); c(t + .5, .9); return 1.3; },
    silence: () => 2.6
  };
  const mute = () => { if (bus) { bus.gain.setTargetAtTime(0, ac.currentTime, .03); } };
  const play = n => { const t = audio(); mute(); bus = ac.createGain(); bus.connect(out); return SOUND[n](t); };

  /* ---- hero: place the drop and the tap button on the picture ---- */
  const hero = $('#hero'), drop = $('.drop'), off = $('.turnoff');
  const place = () => {
    const W = hero.clientWidth, H = hero.clientHeight, tall = innerWidth <= 820;
    const [iw, ih, sx, sy, hx, hy, f] = tall ? [860, 2365, .2643, .7508, .66, .722, .0167] : [1920, 1080, .6695, .507, .885, .345, .035];
    const k = Math.max(W / iw, H / ih), ox = tall ? (W - iw * k) / 2 : W - iw * k, oy = tall ? H - ih * k : (H - ih * k) / 2;
    drop.style.left = ox + iw * k * sx + 'px'; drop.style.top = oy + ih * k * sy + 'px'; drop.style.setProperty('--fall', ih * k * f + 'px');
    off.style.left = ox + iw * k * hx + 'px'; off.style.top = oy + ih * k * hy + 'px';
  };
  place(); addEventListener('resize', place); addEventListener('load', place);
  const dropNow = () => { drop.classList.remove('go'); void drop.offsetWidth; drop.classList.add('go'); };
  if (!calm) { setTimeout(dropNow, 700); setInterval(dropNow, 2800); }
  const LINES = ['Still dripping.', 'Tighter?', 'Still dripping.', 'Mind, you’ll break it.'];
  let turns = 0;
  $('#turnoff').addEventListener('click', e => {
    play('drip'); dropNow();
    if (turns < LINES.length) e.currentTarget.textContent = LINES[turns++];
    else { off.innerHTML = `<a href="tel:${S.phoneIntl}">Right. Ring ${S.phoneDisplay}</a>`; off.firstChild.focus({ preventScroll: true }); }
  });

  /* ---- noise picker ---- */
  const stage = $('#stage'), shots = $('#shots'), tabs = $$('.tabs button'), arts = $$('.stage .card'), playBtn = $('#play'), playTxt = $('#play span');
  let now, timer;
  const small = matchMedia('(max-width:820px)');
  const shot = n => {
    let im = shots.querySelector(`[data-s="${n}"]`);
    if (!im) { im = new Image(); im.alt = ''; im.dataset.s = n; im.decoding = 'async'; im.src = src(small.matches ? n + '-sq' : n); shots.append(im); }
    return im;
  };
  const hush = () => { clearTimeout(timer); stage.classList.remove('playing'); playTxt.textContent = now === 'silence' ? 'Play nothing' : 'Play it again'; };
  const sound = () => {
    hush(); void stage.offsetWidth;
    const len = play(now); stage.classList.add('playing');
    playTxt.textContent = now === 'silence' ? 'Listen…' : 'Playing';
    timer = setTimeout(() => { hush(); if (now === 'silence') playTxt.textContent = 'That was it'; }, len * 1000);
  };
  const pick = (n, loud) => {
    now = n; stage.dataset.n = n;
    tabs.forEach(t => { const on = t.dataset.n === n; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; if (on && loud) { const row = t.parentElement; row.scrollTo({ left: t.offsetLeft - (row.clientWidth - t.offsetWidth) / 2, behavior: calm ? 'auto' : 'smooth' }); } });
    arts.forEach(a => { a.hidden = a.dataset.n !== n; });
    const im = shot(n); $$('#shots img').forEach(i => i.classList.toggle('on', i === im));
    if (loud) {
      sound();
      scrollTo({ top: stage.getBoundingClientRect().top + scrollY - $('.top').offsetHeight - $('.tabs-row').offsetHeight + 1, behavior: calm ? 'auto' : 'smooth' });
    } else { hush(); playTxt.textContent = 'Play it'; }
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(t.dataset.n, true));
    t.addEventListener('keydown', e => {
      const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
      e.preventDefault(); const nx = tabs[(i + d + tabs.length) % tabs.length]; nx.focus(); pick(nx.dataset.n, true);
    });
  });
  playBtn.addEventListener('click', sound);
  arts.forEach(a => { a.hidden = a.dataset.n !== 'glug'; });
  stage.dataset.n = 'glug';
  new IntersectionObserver((en, ob) => { if (en.some(e => e.isIntersecting)) { ob.disconnect(); if (!now) pick('glug', false); setTimeout(() => tabs.forEach(t => shot(t.dataset.n)), 900); } }, { rootMargin: '700px' }).observe(stage);

  /* ---- ceiling stains, ending in Kerry ---- */
  const KERRY = [[-9.37,52.57],[-9.67,52.51],[-9.93,52.41],[-9.83,52.38],[-9.86,52.28],[-9.77,52.25],[-9.92,52.23],[-10.03,52.31],[-10.16,52.29],[-10.25,52.28],[-10.36,52.23],[-10.46,52.17],[-10.45,52.10],[-10.27,52.12],[-9.98,52.12],[-9.76,52.15],[-9.98,52.07],[-10.10,52.03],[-10.30,51.97],[-10.40,51.91],[-10.34,51.79],[-10.17,51.82],[-10.13,51.74],[-9.90,51.81],[-9.60,51.87],[-9.90,51.76],[-9.82,51.72],[-9.62,51.77],[-9.45,51.84],[-9.30,51.90],[-9.20,51.98],[-9.12,52.05],[-9.19,52.10],[-9.25,52.20],[-9.17,52.27],[-9.30,52.36],[-9.35,52.45],[-9.33,52.54]]
    .map(([x, y]) => [100 + (x + 9.79) * 135, 100 - (y - 52.145) * 220]);
  const blob = (r, n, j, s) => Array.from({ length: n }, (_, i) => { const a = i / n * 6.283, q = r * (1 + j * Math.sin(a * 3 + s) + j * .6 * Math.sin(a * 5 + s * 2)); return [100 + q * Math.cos(a), 100 + q * .9 * Math.sin(a)]; });
  const curve = (p, k = 6) => p.map((b, i) => { const a = p[(i - 1 + p.length) % p.length], c = p[(i + 1) % p.length], d = p[(i + 2) % p.length]; return `${i ? '' : `M${b[0].toFixed(1)} ${b[1].toFixed(1)}`}C${(b[0] + (c[0] - a[0]) / k).toFixed(1)} ${(b[1] + (c[1] - a[1]) / k).toFixed(1)} ${(c[0] - (d[0] - b[0]) / k).toFixed(1)} ${(c[1] - (d[1] - b[1]) / k).toFixed(1)} ${c[0].toFixed(1)} ${c[1].toFixed(1)}`; }).join('') + 'Z';
  $$('.weeks svg').forEach((v, i) => {
    const p = [blob(5, 8, .08, 1), blob(15, 10, .1, 2), blob(34, 12, .09, 5.1), blob(58, 14, .11, .6), KERRY][i], d = curve(p, i === 4 ? 9 : 6);
    v.innerHTML = `<defs><radialGradient id="st${i}"><stop offset="0" stop-color="#b98a4a" stop-opacity=".2"/><stop offset=".7" stop-color="#b07a35" stop-opacity=".38"/><stop offset="1" stop-color="#94591d" stop-opacity=".6"/></radialGradient><clipPath id="cp${i}"><path d="${d}"/></clipPath></defs>
      <path d="${d}" fill="url(#st${i})" stroke="#8a4f17" stroke-opacity=".75" stroke-width="${i < 2 ? 1.4 : 2.6}" stroke-linejoin="round"/>
      ${i > 1 ? `<g clip-path="url(#cp${i})"><path d="${d}" fill="none" stroke="#a5672a" stroke-opacity=".45" stroke-width="1.6" transform="translate(100 100) scale(.82) translate(-100 -100)"/><path d="${d}" fill="#8a4f17" fill-opacity=".12" transform="translate(${100 + i} 104) scale(.5) translate(-100 -100)"/></g>` : ''}`;
  });

  /* ---- jobs: the picture follows the row you're on ---- */
  const jobImg = $('#jobImg');
  $$('#jobList li').forEach(li => li.addEventListener('mouseenter', () => { jobImg.src = src('job-' + li.dataset.img); }));

  /* ---- map: km east and north of Mallow, as the crow flies ---- */
  const TOWNS = [['Dromahane', -3, -3.6, 'r'], ['Ballyclogh', -6.9, 3, 'a'], ['Mourneabbey', .8, -7.6, 'l'], ['Killavullen', 8.6, .9, 'r'], ['Lombardstown', -9.3, -2, 'bl'], ['Doneraile', 3.9, 8.7, 'r'], ['Buttevant', -2, 10.3, 'l'], ['Castletownroche', 12.2, 3.7, 'a'], ['Banteer', -17.2, -1.1, 'a'], ['Kanturk', -18.1, 4.1, 'a']];
  const LAB = { r: [11, 5, 'start'], l: [-11, 5, 'end'], a: [0, -12, 'middle'], bl: [-18, 24, 'middle'] };
  $('#map').innerHTML = [200, 150, 100, 50].map(r => `<circle class="r" r="${r}"/>`).join('')
    + '<circle class="w" r="200"/><circle class="w" r="200"/><circle class="w" r="200"/>'
    + [[100, '10 km'], [150, '15 km']].map(([r, t]) => `<text class="k" x="${r * .707}" y="${r * .707 + 4}" text-anchor="middle">${t}</text>`).join('')
    + TOWNS.map(([n, x, y, p]) => { const [dx, dy, an] = LAB[p]; return `<circle cx="${x * 10}" cy="${-y * 10}" r="5" fill="#33101b"/><text x="${x * 10 + dx}" y="${-y * 10 + dy}" text-anchor="${an}">${n}</text>`; }).join('')
    + '<circle r="13" fill="#f6a5b4" stroke="#33101b" stroke-width="4"/><text class="m" x="-20" y="8" text-anchor="end">Mallow</text>';

  /* ---- text builder: writes a text on the visitor's own phone, stores nothing ---- */
  const form = $('#job'), val = s => $(s).value.trim();
  const message = () => {
    const does = $$('.chips input:checked').map(i => i.value), what = val('#what'), name = val('#name'), where = val('#where');
    const list = does.length > 1 ? does.slice(0, -1).join(', ') + ' and ' + does.at(-1) : does[0];
    const unsure = /^no idea$/i.test(what);
    let thing = what && !unsure ? what.replace(/^(The|A|My) /, m => m.toLowerCase()) : 'something';
    if (what && !unsure && !/^(the|a|an|my|our) /i.test(thing)) thing = 'the ' + thing.toLowerCase();
    let t = `Hi${name ? `, ${name} here` : ''}${where ? `${name ? '' : ','} in ${where}` : ''}. `;
    t += list ? `${thing[0].toUpperCase() + thing.slice(1)}${thing === 'something' ? ' in the house' : ''} is ${list}.` : what && !unsure ? `I need someone to look at ${thing}.` : 'There’s something wrong with the heating or plumbing.';
    if (unsure) t += ' No idea what it is.';
    return t + ' Can you give me a ring when you’re free?';
  };
  const update = () => {
    const m = message(); $('#msg').textContent = m;
    $('#send').href = `sms:${S.phoneIntl}?&body=${encodeURIComponent(m)}`;
    if (S.whatsapp) { $('#wa').hidden = false; $('#wa').href = `https://wa.me/${S.whatsapp}?text=${encodeURIComponent(m)}`; }
  };
  form.addEventListener('input', update);
  form.addEventListener('submit', e => e.preventDefault());
  $$('#send,#wa').forEach(a => a.addEventListener('click', e => { if (S.previewMode) { e.preventDefault(); $('#note').textContent = 'This is a preview, so nothing was sent. On the live site this opens your phone with the text above ready to go.'; } }));
  $('#copy').addEventListener('click', async () => { try { await navigator.clipboard.writeText(message()); $('#note').textContent = 'Copied. Paste it into a text to ' + S.phoneDisplay + '.'; } catch { $('#note').textContent = 'Press and hold the blue message to copy it.'; } });
  $$('[data-pick]').forEach(a => a.addEventListener('click', () => { $$('.chips input').forEach(i => { i.checked = i.dataset.n === a.dataset.pick; }); mute(); update(); }));
  update();

  /* ---- phone bar appears once the hero is gone ---- */
  new IntersectionObserver(([e]) => $('.bar').classList.toggle('up', !e.isIntersecting), { rootMargin: '-45% 0px 0px' }).observe(hero);
})();
