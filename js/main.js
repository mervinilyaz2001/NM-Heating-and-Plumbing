/* NM Heating & Plumbing. No libraries. Sections: settings, sounds, hero tap,
   noise picker, sound wave, jobs picture, map, text builder, mobile bar. */
(() => {
  const S = window.SITE, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const IMG = window.IMG || {};                       // filled in by the one-file preview
  const src = n => IMG[n] || `assets/img/${n}.webp`;

  /* ---- settings ---- */
  $$('[data-tel]').forEach(a => {
    a.href = 'tel:' + S.phoneIntl;
    a.innerHTML = a.innerHTML.replace('087 681 1414', S.phoneDisplay);
  });
  if (S.hours) { $('#hours').textContent = S.hours; $('#hours').hidden = false; }
  if (S.rgiNumber) { $('#rgi').textContent = ` Ours is RGI ${S.rgiNumber}.`; $('#rgi').hidden = false; }
  const extras = [S.insured && 'Fully insured', S.freeQuotes && 'Free quotes'].filter(Boolean).join(' · ');
  if (extras) { $('#extras').textContent = extras; $('#extras').hidden = false; }

  /* ---- sounds: all made in the browser, no audio files ---- */
  let ac, out, ear;
  const audio = () => {
    if (!ac) {
      ac = new (window.AudioContext || window.webkitAudioContext)();
      out = ac.createGain(); out.gain.value = .55;
      const wet = ac.createConvolver(), n = ac.sampleRate * .9, buf = ac.createBuffer(2, n, ac.sampleRate);
      for (let c = 0; c < 2; c++) { const d = buf.getChannelData(c); for (let i = 0; i < n; i++) d[i] = (Math.random() * 2 - 1) * (1 - i / n) ** 3.2; }
      wet.buffer = buf; const wg = ac.createGain(); wg.gain.value = .32;       // a small tiled bathroom
      const comp = ac.createDynamicsCompressor();
      out.connect(comp); out.connect(wet); wet.connect(wg); wg.connect(comp); comp.connect(ac.destination);
      ear = ac.createAnalyser(); ear.fftSize = 2048; ear.smoothingTimeConstant = 0; comp.connect(ear);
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

  /* ---- hero: the falling drop is a strip of rendered frames, laid exactly over the picture ---- */
  const hero = $('#hero'), drop = $('.drop'), off = $('.turnoff');
  const PIC = {                     // picture size, drop area (x, y, w, h as fractions), tap button (x, y)
    wide: { w: 1840, h: 1035, d: [.5297, .63042, .06256, .32238], b: [.845, .47] },
    tall: { w: 860, h: 2000, d: [.24976, .79213, .1035, .12673], b: [.62, .925] }
  };
  const FRAMES = 13, STEP = [[1, 260], [2, 260], [3, 240], [4, 220], [5, 200], [6, 90], [7, 28], [8, 28], [9, 28], [10, 28], [11, 28], [12, 28], [0, 0]];
  let view;
  const place = () => {
    const W = hero.clientWidth, H = hero.clientHeight, tall = innerWidth <= 820, v = PIC[tall ? 'tall' : 'wide'];
    const k = Math.max(W / v.w, H / v.h), ox = tall ? (W - v.w * k) / 2 : W - v.w * k, oy = tall ? H - v.h * k : (H - v.h * k) / 2;
    const [x, y, w, h] = v.d, dw = v.w * k * w, dh = v.h * k * h;
    Object.assign(drop.style, { left: ox + v.w * k * x + 'px', top: oy + v.h * k * y + 'px', width: dw + 'px', height: dh + 'px', backgroundSize: `${dw * FRAMES}px ${dh}px` });
    off.style.left = Math.min(ox + v.w * k * v.b[0], W - off.offsetWidth - 20) + 'px'; off.style.top = oy + v.h * k * v.b[1] + 'px';
    const n = tall ? 'drop-tall' : 'drop-wide';
    if (n !== view && !calm) { view = n; drop.style.backgroundImage = `url("${src(n)}")`; }
  };
  place(); addEventListener('resize', place); addEventListener('load', place);
  let falling;
  const dropNow = () => {
    clearTimeout(falling);
    const go = i => { drop.style.backgroundPosition = `${-STEP[i][0] * drop.clientWidth}px 0`; if (STEP[i + 1]) falling = setTimeout(go, STEP[i][1], i + 1); };
    go(0);
  };
  if (!calm) { dropNow(); setInterval(() => document.hidden || dropNow(), 3200); }
  const LINES = ['Still dripping.', 'Tighter?', 'Still dripping.', 'Mind, you’ll break it.'];
  let turns = 0;
  $('#turnoff').addEventListener('click', e => {
    play('drip');
    if (turns < LINES.length) e.currentTarget.textContent = LINES[turns++];
    else { off.innerHTML = `<a href="tel:${S.phoneIntl}">Right. Ring ${S.phoneDisplay}</a>`; off.firstChild.focus({ preventScroll: true }); }
  });

  /* ---- noise picker ---- */
  const stage = $('#stage'), shots = $('#shots'), tabs = $$('.tabs button'), arts = $$('.stage .card'), playBtn = $('#play'), playTxt = $('#play span');
  let now, timer;
  const wave = $('#wave'), pen = wave.getContext('2d'), buf = new Float32Array(2048);
  let raf;
  /* the line under the picture is the sound itself: loudest slice of each moment, newest on the right */
  const trail = [];
  const draw = () => {
    const r = Math.min(devicePixelRatio || 1, 2), w = wave.clientWidth, h = wave.clientHeight;
    if (wave.width !== Math.round(w * r)) { wave.width = Math.round(w * r); wave.height = Math.round(h * r); }
    const n = Math.ceil(w / 4), mid = h / 2;
    pen.setTransform(r, 0, 0, r, 0, 0); pen.clearRect(0, 0, w, h); pen.fillStyle = 'rgba(255,255,255,.8)';
    while (trail.length > n) trail.shift();
    for (let i = 0; i < n; i++) { const v = trail[trail.length - n + i] || 0, a = Math.max(.5, v * mid * .92); pen.fillRect(i * 4, mid - a, 1.5, a * 2); }
  };
  const listen = () => {
    ear.getFloatTimeDomainData(buf); const part = 512;
    for (let i = 0; i < 2048; i += part) { let m = 0; for (let j = i; j < i + part; j++) m = Math.max(m, Math.abs(buf[j])); trail.push(Math.min(1, m * 1.25)); }
    draw(); raf = stage.classList.contains('playing') || trail.some(v => v > .01) ? requestAnimationFrame(listen) : 0;
  };
  const small = matchMedia('(max-width:820px)');
  const shot = n => {
    let im = shots.querySelector(`[data-s="${n}"]`);
    if (!im) { im = new Image(); im.alt = ''; im.dataset.s = n; im.decoding = 'async'; im.src = src(small.matches ? n + '-sq' : n); shots.append(im); }
    return im;
  };
  const hush = () => { clearTimeout(timer); stage.classList.remove('playing'); playTxt.textContent = now === 'silence' ? 'Play nothing' : 'Play it again'; };
  const sound = () => {
    hush(); trail.length = 0; void stage.offsetWidth;
    const len = play(now); stage.classList.add('playing'); if (!raf) raf = requestAnimationFrame(listen);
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
  new IntersectionObserver((en, ob) => { if (en.some(e => e.isIntersecting)) { ob.disconnect(); if (!now) pick('glug', false); draw(); setTimeout(() => tabs.forEach(t => shot(t.dataset.n)), 900); } }, { rootMargin: '700px' }).observe(stage);
  addEventListener('resize', draw);

  /* ---- jobs: the picture follows the row you're on ---- */
  const jobImg = $('#jobImg');
  $$('#jobList li').forEach(li => li.addEventListener('mouseenter', () => { jobImg.src = src('job-' + li.dataset.img); }));

  /* ---- map: km east and north of Mallow, as the crow flies ---- */
  const TOWNS = [['Dromahane', -3, -3.6, 'r'], ['Ballyclogh', -6.9, 3, 'a'], ['Mourneabbey', .8, -7.6, 'l'], ['Killavullen', 8.6, .9, 'r'], ['Lombardstown', -9.3, -2, 'bl'], ['Doneraile', 3.9, 8.7, 'r'], ['Buttevant', -2, 10.3, 'l'], ['Castletownroche', 12.2, 3.7, 'a'], ['Banteer', -17.2, -1.1, 'a'], ['Kanturk', -18.1, 4.1, 'a']];
  const LAB = { r: [11, 5, 'start'], l: [-11, 5, 'end'], a: [0, -12, 'middle'], bl: [-18, 24, 'middle'] };
  $('#map').innerHTML = [200, 150, 100, 50].map(r => `<circle class="r" r="${r}"/>`).join('')
    + '<circle class="w" r="200"/><circle class="w" r="200"/><circle class="w" r="200"/>'
    + [[100, '10 km'], [150, '15 km']].map(([r, t]) => `<text class="k" x="${r * .707}" y="${r * .707 + 4}" text-anchor="middle">${t}</text>`).join('')
    + TOWNS.map(([n, x, y, p]) => { const [dx, dy, an] = LAB[p]; return `<circle cx="${x * 10}" cy="${-y * 10}" r="3.5" class="t"/><text x="${x * 10 + dx}" y="${-y * 10 + dy}" text-anchor="${an}">${n}</text>`; }).join('')
    + '<circle r="7" class="h"/><text class="m" x="-14" y="8" text-anchor="end">Mallow</text>';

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
