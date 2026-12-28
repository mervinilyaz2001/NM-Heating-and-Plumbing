/* NM Heating & Plumbing. No libraries.
   In order: settings, sounds, stopcock, problem checker, power flush, ceiling, fridge card, area, text builder, menu and bar. */
(() => {
  const S = window.SITE, $ = s => document.querySelector(s), $$ = s => [...document.querySelectorAll(s)];
  const calm = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const IMG = window.IMG || {};                       // filled in by the one-file preview
  const src = n => IMG[n] || `assets/img/${n}.webp`;
  const clamp = (v, a, b) => Math.min(b, Math.max(a, v));

  /* ---- settings ---- */
  $$('[data-tel],[data-tel-only]').forEach(a => {
    a.href = 'tel:' + S.phoneIntl;
    if ('tel' in a.dataset) a.innerHTML = a.innerHTML.replace('087 681 1414', S.phoneDisplay);
  });
  $$('[data-land]').forEach(a => { a.hidden = !S.landlineIntl; a.href = 'tel:' + S.landlineIntl; a.textContent = S.landlineDisplay; });
  $$('[data-num]').forEach(b => { b.textContent = S.phoneDisplay; });
  $$('[data-rating]').forEach(b => { b.textContent = S.googleRating; });
  $$('[data-count]').forEach(b => { b.textContent = S.googleCount; });
  $$('[data-google]').forEach(a => { a.href = S.googleUrl; });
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
    click: t => { const c = (at, v) => { noise(at, .02, 'highpass', 2200, 1, env(at, .001, .014, v)); tone(at, 1900, 1100, .001, .02, v * .4, 'square'); tone(at, 210, 120, .001, .05, v * .6); }; c(t, .9); c(t + .5, .9); return 1.3; }
  };
  const mute = () => { if (bus) { bus.gain.setTargetAtTime(0, ac.currentTime, .03); } };
  const play = n => { const t = audio(); mute(); bus = ac.createGain(); bus.connect(out); return SOUND[n](t); };

  /* ---- the stopcock. Places are fractions of the right half of the picture ---- */
  const AT = { hub: [.35876, .75836], leak: [.52189, .38899], gauge: [.69074, .19404], unit: .09598, frame: [.13929, .57809, .43026, .38516] };
  const SHUT = 540, FRAMES = 15, STEP = 90 / FRAMES;  // a turn and a half; the handle looks the same every quarter turn
  const rig = $('.rig-in'), handle = $('.handle'), grab = $('#grab'), needle = $('.needle g'), state = $('#state'), can = $('#water'), g = can.getContext('2d');
  const pct = (el, x, y, w, h) => Object.assign(el.style, { left: 50 + x * 50 + '%', top: y * 100 + '%', width: w * 50 + '%', ...(h ? { height: h * 100 + '%' } : { aspectRatio: '1' }) });
  pct(handle, ...AT.frame);
  const ratio = 2200 / 1210 / 2, nw = AT.unit * 100 / 43;
  pct($('.needle'), AT.gauge[0] - nw / 2, AT.gauge[1] - nw / 2 * ratio, nw);
  const gd = AT.unit * 3.8; pct(grab, AT.hub[0] - gd / 2, AT.hub[1] - gd / 2 * ratio, gd);
  handle.style.backgroundImage = `url("${src('stop-turn')}")`; handle.style.backgroundSize = `${FRAMES * 100}% 100%`;

  let turned = 0, bar = 3.4, seen = '', W = 0, H = 0, U = 1, lid = null;
  const say = (key, text, sub, on) => {
    if (seen === key) return; seen = key;
    $('#say').textContent = text; if (sub) $('#sub').textContent = sub;
    $('#onoff').textContent = on ? 'On' : 'Off'; state.classList.toggle('off', !on);
    $('#stateRing').hidden = on; $('#turn').textContent = on ? 'Turn it for me' : 'Turn it back on';
  };
  const SUB = 'That’s a stopcock. There’s one in your house that does the same job.';
  const setTurn = a => {
    const wrong = a < -14 && turned === 0; turned = clamp(a, 0, SHUT);
    const f = Math.round((turned % 90) / STEP) % FRAMES;
    handle.style.backgroundPosition = `${f / (FRAMES - 1) * 100}% 0`;
    const p = Math.round(turned / SHUT * 100);
    grab.setAttribute('aria-valuenow', p); grab.setAttribute('aria-valuetext', p === 0 ? 'Water fully on' : p === 100 ? 'Water off' : `${p}% closed`);
    if (p === 100) say('off', 'That’s it. Water’s off.', 'In your own house, open the cold taps next to drain what’s left. Then ring.', false);
    else if (p > 60) say('near', 'Nearly there.', SUB, true);
    else if (p > 4) say('go', 'Keep going.', SUB, true);
    else if (wrong) say('wrong', 'Other way. Clockwise.', SUB, true);
    else if (seen !== 'wrong') say('on', 'Pipe’s gone. Turn the tap clockwise.', SUB, true);
    if (calm) still();
  };
  const flow = () => (1 - turned / SHUT) ** 1.3;

  let hold = null, glide = 0;
  const angle = e => { const r = grab.getBoundingClientRect(); return Math.atan2(e.clientY - r.top - r.height / 2, e.clientX - r.left - r.width / 2) * 180 / Math.PI; };
  const touched = () => { grab.classList.remove('hint'); cancelAnimationFrame(glide); };
  grab.classList.add('hint');
  grab.addEventListener('pointerdown', e => { touched(); hold = { a: angle(e), t: turned }; grab.setPointerCapture(e.pointerId); });
  grab.addEventListener('pointermove', e => {
    if (!hold) return;
    const a = angle(e); let d = a - hold.a; if (d > 180) d -= 360; if (d < -180) d += 360;
    hold.a = a; hold.t = clamp(hold.t + d, -40, SHUT + 25); setTurn(hold.t);
  });
  ['pointerup', 'pointercancel'].forEach(n => grab.addEventListener(n, () => { hold = null; }));
  grab.addEventListener('keydown', e => {
    const d = { ArrowRight: 30, ArrowUp: 30, ArrowLeft: -30, ArrowDown: -30, PageUp: 90, PageDown: -90, Home: -SHUT, End: SHUT }[e.key];
    if (d) { e.preventDefault(); touched(); setTurn(turned + d); }
  });
  $('#turn').addEventListener('click', () => {
    touched(); const from = turned, to = turned >= SHUT ? 0 : SHUT, t0 = performance.now(), len = calm ? 0 : 1500;
    const go = t => { const k = len ? clamp((t - t0) / len, 0, 1) : 1, e = k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2; setTurn(from + (to - from) * e); if (k < 1) glide = requestAnimationFrame(go); };
    glide = requestAnimationFrame(go);
  });

  /* water: a few hundred short streaks thrown from the joint, falling, and splashing on the card below */
  const size = () => {
    const r = Math.min(devicePixelRatio || 1, 2); W = can.clientWidth; H = can.clientHeight; U = W / 10;
    can.width = Math.round(W * r); can.height = Math.round(H * r); g.setTransform(r, 0, 0, r, 0, 0); g.lineCap = 'round';
    const c = can.getBoundingClientRect(), s = state.getBoundingClientRect(); lid = { x0: (s.left - c.left) / U, x1: (s.right - c.left) / U, y: (s.top - c.top) / U };
  };
  const drops = [], JETS = [[107, 13.6, 3.5, .46], [40, 9.5, 7, .2], [95, 9, 20, .16], [-70, 5, 34, .18]], G = 34, BINS = Array.from({ length: 12 }, () => []);
  let ease = innerWidth < 821 ? .6 : 1, lag = 1 / 60, owed = 0, dripIn = 0, last = 0, clock = 0;
  const spawn = (deg, v, back) => {
    const a = deg * Math.PI / 180, dx = Math.cos(a) * v, dy = -Math.sin(a) * v;
    const d = { x: AT.leak[0] * 10 + (Math.random() - .5) * .16, y: AT.leak[1] * 11, vx: dx, vy: dy, w: .012 + Math.random() ** 5 * .06, o: .16 + Math.random() ** 2 * .6, l: .02 + Math.random() * .035, b: 0 };
    d.x += dx * back; d.y += dy * back; drops.push(d);
  };
  const step = dt => {
    const f = flow(); clock += dt;
    owed += dt * 2600 * ease * f;
    while (owed > 1) {
      owed--; let r = Math.random(), j = 0; while (r > JETS[j][3] && j < JETS.length - 1) { r -= JETS[j][3]; j++; }
      const [deg, v, fan] = JETS[j], sway = Math.sin(clock * 7 + j * 2) * 1.5;
      spawn(deg + sway + (Math.random() + Math.random() - 1) * fan, v * (.3 + .7 * Math.sqrt(f)) * (.9 + Math.random() * .16), Math.random() * dt);
    }
    if (f < .3 && (dripIn -= dt) < 0 && clock - (step.shut || clock) < 6) { dripIn = f > 0 ? .16 : .55 + Math.random() * .5; drops.push({ x: AT.leak[0] * 10, y: AT.leak[1] * 11 + .3, vx: 0, vy: .4, w: .1, o: .95, l: .012, b: 0 }); }
    if (f > 0) step.shut = clock;
    for (let i = drops.length - 1; i >= 0; i--) {
      const d = drops[i], was = d.y; d.vy += G * dt; d.x += d.vx * dt; d.y += d.vy * dt;
      if (lid && d.b < 1 && was < lid.y && d.y >= lid.y && d.x > lid.x0 && d.x < lid.x1) { d.b++; d.y = lid.y; d.vy *= -.1 - Math.random() * .16; d.vx = d.vx * .5 + (Math.random() - .5) * 5; d.w *= .8; d.o *= .75; d.l = .02; }
      else if (d.y > 11.3 || d.b && d.y > lid.y + .25) drops.splice(i, 1);
    }
  };
  const draw = () => {
    g.clearRect(0, 0, W, H);
    const f = flow();
    if (f > .05) { const x = AT.leak[0] * W, y = AT.leak[1] * H, r = U * (1 + 1.5 * f), m = g.createRadialGradient(x, y - r * .25, 0, x, y - r * .25, r); m.addColorStop(0, `rgba(226,240,255,${.34 * f})`); m.addColorStop(1, 'rgba(226,240,255,0)'); g.fillStyle = m; g.fillRect(x - r, y - r * 1.3, r * 2, r * 2.3); }
    // drawn in 12 batches (4 strengths, 3 widths) instead of one stroke per drop, to stay smooth on phones
    for (const b of BINS) b.length = 0;
    for (const d of drops) BINS[Math.min(3, d.o * 4 | 0) * 3 + (d.w < .02 ? 0 : d.w < .045 ? 1 : 2)].push(d);
    BINS.forEach((b, i) => {
      if (!b.length) return;
      g.strokeStyle = `rgba(232,243,255,${((i / 3 | 0) + .55) / 4})`; g.lineWidth = Math.max(.7, [.015, .031, .062][i % 3] * U); g.beginPath();
      for (const d of b) { g.moveTo(d.x * U, d.y * U); g.lineTo((d.x - d.vx * d.l) * U, (d.y - (d.vy - G * d.l * .5) * d.l) * U); }
      g.stroke();
    });
    needle.setAttribute('transform', `rotate(${45 * bar - 135})`);
  };
  const still = () => { drops.length = 0; for (let i = 0; i < 70; i++) step(1 / 60); bar = 3.4 * flow(); draw(); };
  let near = false;
  const tick = t => {
    if (!near || document.hidden) { last = 0; return; }
    const raw = last ? (t - last) / 1000 : 1 / 60, dt = Math.min(.04, raw); last = t;
    lag += (Math.min(raw, .1) - lag) * .06; if (lag > .024 && ease > .25) ease -= .01;   // slow phone: fewer drops
    bar += ((flow() ** .7 * 3.4 + (flow() > .1 ? Math.sin(t / 90) * .035 + Math.sin(t / 37) * .025 : 0)) - bar) * Math.min(1, dt * 6);
    step(dt); draw(); requestAnimationFrame(tick);
  };
  const wake = () => { if (near && !calm && !last && !document.hidden) requestAnimationFrame(tick); };
  size(); setTurn(0); ['resize', 'load'].forEach(n => addEventListener(n, () => { size(); if (calm) still(); }));
  if (calm) still(); else { new IntersectionObserver(([e]) => { near = e.isIntersecting; wake(); }).observe(rig); document.addEventListener('visibilitychange', wake); }

  /* ---- problem checker ---- */
  const SAYS = { burst: 'We’ve a burst pipe.', ceiling: 'There’s a stain on the ceiling.', sink: 'There’s a leak under the sink.', tap: 'A tap won’t stop dripping.', toilet: 'The toilet won’t stop running.', pipes: 'The pipes are banging.', shower: 'The shower’s only a dribble.', noheat: 'There’s no heat at all.', nohot: 'There’s no hot water.', coldtop: 'A radiator is cold at the top.', coldbottom: 'A radiator is cold at the bottom.', light: 'The boiler won’t light.', rumble: 'The boiler is rumbling.', drop: 'The boiler keeps losing pressure.' };
  const HEAT = ['noheat', 'nohot', 'coldtop', 'coldbottom', 'light', 'rumble', 'drop', 'flush', 'check', 'service'];
  const tabs = $$('.picks button'), sheets = $('#sheets'), pages = $$('.sheet');
  sheets.insertAdjacentHTML('afterbegin', '<div class="shot"><canvas aria-hidden="true"></canvas><button class="hear" type="button"><svg aria-hidden="true"><use href="#i-play"/></svg><span></span></button></div>');
  const shot = $('.shot'), hear = $('.hear'), wave = $('.shot canvas'), pen = wave.getContext('2d'), buf = new Float32Array(2048), trail = [];
  let now, raf = 0;
  const line = () => {
    const r = Math.min(devicePixelRatio || 1, 2), w = wave.clientWidth, h = wave.clientHeight, n = Math.ceil(w / 4), mid = h * .58;
    if (wave.width !== Math.round(w * r)) { wave.width = Math.round(w * r); wave.height = Math.round(h * r); }
    pen.setTransform(r, 0, 0, r, 0, 0); pen.clearRect(0, 0, w, h); pen.fillStyle = 'rgba(255,255,255,.85)';
    while (trail.length > n) trail.shift();
    for (let i = 0; i < n; i++) { const a = Math.max(.5, (trail[trail.length - n + i] || 0) * mid * .7); pen.fillRect(i * 4, mid - a, 1.5, a * 2); }
  };
  const listen = () => {
    ear.getFloatTimeDomainData(buf);
    for (let i = 0; i < 2048; i += 512) { let m = 0; for (let j = i; j < i + 512; j++) m = Math.max(m, Math.abs(buf[j])); trail.push(Math.min(1, m * 1.25)); }
    line(); raf = trail.some(v => v > .01) ? requestAnimationFrame(listen) : 0;
  };
  hear.addEventListener('click', () => { play(pages.find(p => p.dataset.k === now).dataset.sound); trail.length = 0; trail.push(.02); if (!raf) raf = requestAnimationFrame(listen); });
  const LABEL = { drip: 'Hear the drip', bang: 'Hear the bang', glug: 'Hear the gurgle', click: 'Hear the click', rumble: 'Hear the rumble' };
  pages.forEach(p => { p.id = 's-' + p.dataset.k; p.setAttribute('role', 'tabpanel'); p.setAttribute('aria-labelledby', 't-' + p.dataset.k); });
  tabs.forEach(t => { t.type = 'button'; t.id = 't-' + t.dataset.k; t.setAttribute('aria-controls', 's-' + t.dataset.k); });
  let seenShots = false;
  const paint = p => { if (seenShots) { shot.style.backgroundImage = `url("${src(p.dataset.img)}")`; shot.style.backgroundPosition = p.dataset.pos; } };
  const pick = (k, move) => {
    now = k; mute(); trail.length = 0;
    tabs.forEach(t => { const on = t.dataset.k === k; t.setAttribute('aria-selected', on); t.tabIndex = on ? 0 : -1; });
    pages.forEach(p => { p.hidden = p.dataset.k !== k; if (!p.hidden) { paint(p); hear.hidden = wave.hidden = !p.dataset.sound; if (p.dataset.sound) { $('.hear span').textContent = LABEL[p.dataset.sound]; line(); } } });
    if (move && innerWidth <= 960) sheets.scrollIntoView({ behavior: calm ? 'auto' : 'smooth', block: 'start' });
  };
  tabs.forEach((t, i) => {
    t.addEventListener('click', () => pick(t.dataset.k, true));
    t.addEventListener('keydown', e => {
      const d = { ArrowDown: 2, ArrowUp: -2, ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (!d) return;
      e.preventDefault(); const nx = tabs[(i + d + tabs.length) % tabs.length]; pick(nx.dataset.k); nx.focus();
    });
  });
  pick('burst');
  new IntersectionObserver((en, ob) => { if (en.some(e => e.isIntersecting)) { ob.disconnect(); seenShots = true; paint(pages.find(p => p.dataset.k === now)); line(); } }, { rootMargin: '600px' }).observe(sheets);
  addEventListener('resize', line);

  /* ---- power flush: drag from before to after. Bubbles show where the water can get through ---- */
  const PIPE = { x0: .124, x1: .876, top: .187, bot: .673, first: .1472, gap: .1008 };  // printed by tools/flush.py
  const ba = $('#ba'), wash = $('#wash'), flowCan = $('#flow'), fg = flowCan.getContext('2d'), beads = [];
  let fw = 0, fh = 0, fNear = false, fLast = 0;
  const col = i => PIPE.first + PIPE.gap * i;
  // up one of the left columns, over the top, down one of the right. Before the flush only the outer ones are open.
  const route = clean => {
    const a = clean ? Math.random() * 4 | 0 : 0, b = clean ? 4 + (Math.random() * 4 | 0) : 7, j = () => (Math.random() - .5) * PIPE.gap * .34, up = col(a) + j(), dn = col(b) + j(), t = PIPE.top + j() * .8, y = PIPE.bot + j() * .8;
    return [[PIPE.x0, y], [up, y], [up, t], [dn, t], [dn, y], [PIPE.x1, y]];
  };
  for (let i = 0; i < 90; i++) beads.push({ clean: i < 60, s: Math.random(), v: .8 + Math.random() * .4, r: .5 + Math.random() * .8 });
  const spot = (p, s) => {            // s is a share of the whole route
    const L = p.slice(1).map((q, i) => Math.hypot((q[0] - p[i][0]) * 1.6, q[1] - p[i][1])), T = L.reduce((a, b) => a + b); let d = s * T, i = 0;
    while (i < L.length - 1 && d > L[i]) d -= L[i++];
    const k = Math.min(1, d / L[i]); return [p[i][0] + (p[i + 1][0] - p[i][0]) * k, p[i][1] + (p[i + 1][1] - p[i][1]) * k];
  };
  const drawFlow = dt => {
    const r = Math.min(devicePixelRatio || 1, 2), w = flowCan.clientWidth, h = flowCan.clientHeight, cut = wash.value / 100 * w;
    if (w !== fw || h !== fh) { fw = w; fh = h; flowCan.width = Math.round(w * r); flowCan.height = Math.round(h * r); }
    fg.setTransform(r, 0, 0, r, 0, 0); fg.clearRect(0, 0, w, h); fg.fillStyle = 'rgba(255,244,228,.8)'; fg.beginPath();
    for (const b of beads) {
      if (!b.p) b.p = route(b.clean);
      b.s += dt * b.v * (b.clean ? .2 : .085); if (b.s >= 1) { b.s = 0; b.p = route(b.clean); }
      const [x, y] = spot(b.p, b.s), X = x * w, Y = y * h; if (X >= cut !== b.clean) continue;
      const rad = b.r * w / 420; fg.moveTo(X + rad, Y); fg.arc(X, Y, rad, 0, 7);
    }
    fg.fill();
  };
  const flowTick = t => { if (!fNear || document.hidden) { fLast = 0; return; } drawFlow(fLast ? Math.min(.05, (t - fLast) / 1000) : 0); fLast = t; requestAnimationFrame(flowTick); };
  const setWash = () => { const v = +wash.value; ba.style.setProperty('--cut', v + '%'); wash.setAttribute('aria-valuetext', v > 97 ? 'Before the flush' : v < 3 ? 'After the flush' : `${Math.round(100 - v)}% flushed`); if (calm) drawFlow(0); };
  let shown = calm;                    // the first time it comes into view it washes itself halfway, to show it moves
  wash.addEventListener('input', () => { shown = true; setWash(); }); setWash();
  const demo = () => {
    if (shown) return; shown = true; let touched = false; const t0 = performance.now(), stop = () => { touched = true; };
    ['pointerdown', 'keydown'].forEach(n => wash.addEventListener(n, stop, { once: true }));
    const go = t => { if (touched) return; const k = clamp((t - t0 - 500) / 1500, 0, 1), e = k < .5 ? 2 * k * k : 1 - (2 - 2 * k) ** 2 / 2; wash.value = 100 - 44 * e; setWash(); if (k < 1) requestAnimationFrame(go); }; requestAnimationFrame(go);
  };
  new IntersectionObserver((en, ob) => { if (en.some(e => e.isIntersecting)) { ob.disconnect(); demo(); } }, { threshold: .55 }).observe(ba);
  const flowWake = () => { if (fNear && !calm && !fLast && !document.hidden) requestAnimationFrame(flowTick); };
  new IntersectionObserver(([e]) => { fNear = e.isIntersecting; if (calm) drawFlow(0); flowWake(); }).observe(ba); document.addEventListener('visibilitychange', flowWake);

  /* ---- the ceiling, left ---- */
  const LEFT = [['Night one', 'A mark the size of a coin. You’ll look at it at the weekend.'], ['Week one', 'The weekend was busy.'], ['Week three', 'You’ve stopped seeing it. Visitors haven’t.'], ['Month two', '“Was that mark always there?”'], ['Month five', 'It’s the shape of Kerry and the plaster’s gone soft. A small job in the bathroom is now a big job in the sitting room.']];
  const weeks = $('#weeks'), spots = $('#spots');
  const stain = () => {
    const v = +weeks.value, n = Math.round(v);
    [...spots.children].forEach((im, i) => { const d = v - i; im.style.opacity = d >= 0 ? clamp(1.35 - d * 1.35, 0, 1) : clamp(1 + d * 1.2, 0, 1); im.style.transform = `scale(${1 + clamp(d, -1, 1) * .22})`; });
    if ($('#when').textContent !== LEFT[n][0]) { $('#when').textContent = LEFT[n][0]; $('#whenSay').textContent = LEFT[n][1]; weeks.setAttribute('aria-valuetext', LEFT[n][0]); }
  };
  weeks.addEventListener('input', stain);
  new IntersectionObserver((en, ob) => { if (en.some(e => e.isIntersecting)) { ob.disconnect(); spots.innerHTML = [1, 2, 3, 4, 5].map(i => `<img src="${src('stain-' + i)}" alt="" width="640" height="640">`).join(''); stain(); } }, { rootMargin: '600px' }).observe(spots.parentNode);

  /* ---- fridge card ---- */
  $('#print').addEventListener('click', () => print());

  /* ---- area: km east and north of Mallow, as the crow flies ---- */
  const TOWNS = [['Dromahane', -3, -3.6, 'r'], ['Ballyclogh', -6.9, 3, 'r', 1], ['Castlemagner', -12.6, 3, 'e'], ['Mourneabbey', .8, -7.6, 'r'], ['Killavullen', 8.6, .9, 'r'], ['Lombardstown', -9.3, -2, 'b', 1], ['Doneraile', 3.9, 8.7, 'r'], ['Buttevant', -2, 10.3, 'l'], ['Castletownroche', 12.2, 3.7, 'a'], ['Banteer', -17.2, -1.1, 'l'], ['Kanturk', -18.1, 4.1, 'l'], ['Liscarroll', -10.6, 13.4, 'l'], ['Churchtown', -5.9, 14.9, 'a', 1], ['Kildorrery', 15, 11.8, 'a'], ['Glanworth', 19.9, 5.3, 'r', 1], ['Charleville', -2.6, 24, 'r', 1], ['Fermoy', 25.3, 0, 'a', 1], ['Newmarket', -24.2, 8.5, 'a', 1], ['Millstreet', -28.4, -8.8, 'a', 1], ['Blarney', 5.5, -22.9, 'r', 1]];
  const LAB = { r: [10, 4.5, 'start'], l: [-10, 4.5, 'end'], a: [0, -11, 'middle'], b: [0, 21, 'middle'], e: [-14, -11, 'start'] }, K = 8;
  $('#map').innerHTML = [25, 20, 10].map(r => `<circle class="r" r="${r * K}"/>`).join('')
    + [[10, '10 km'], [20, '20 km']].map(([r, t]) => `<text class="k" x="${-r * K * .574}" y="${r * K * .819 + 4}" text-anchor="middle">${t}</text>`).join('')
    + '<line class="ln" x1="0" y1="0" x2="0" y2="0"/>'
    + TOWNS.map(([n, x, y, p, far]) => { const [dx, dy, an] = LAB[p]; return `<g data-t="${n.toLowerCase()}"${far ? ' class="far"' : ''}><circle cx="${x * K}" cy="${-y * K}" r="3.5" class="t"/><text x="${x * K + dx}" y="${-y * K + dy}" text-anchor="${an}">${n}</text></g>`; }).join('')
    + '<circle r="7" class="h"/><text class="m" x="-13" y="7" text-anchor="end">Mallow</text>';
  if (innerWidth <= 600) $('#map').setAttribute('viewBox', '-222 -186 432 372');
  $('#towns').innerHTML = TOWNS.map(t => `<option value="${t[0]}">`).join('');
  $('#near').addEventListener('submit', e => {
    e.preventDefault(); const q = $('#town').value.trim(), k = q.toLowerCase().replace(/^co\.? .*|,.*$/g, '').trim(), t = TOWNS.find(t => t[0].toLowerCase() === k), ln = $('#map .ln');
    $$('#map g').forEach(x => x.classList.toggle('on', !!t && x.dataset.t === k)); ln.setAttribute('x2', t ? t[1] * K : 0); ln.setAttribute('y2', t ? -t[2] * K : 0);
    const km = t && Math.round(Math.hypot(t[1], t[2]));
    $('#nearSay').textContent = !q ? 'Type a town first.' : k === 'mallow' ? 'You’re in Mallow. So is NM.' : !t ? `${q} isn’t on this map. Ring and ask anyway.` : km > 20 ? `${t[0]} is about ${km} km away, as the crow flies. Ring and ask if it’s in range.` : `${t[0]} is about ${km} km away, as the crow flies. Give NM a ring.`;
  });

  /* ---- text builder: writes a text on the visitor's own phone, stores nothing ---- */
  const form = $('#job'), val = s => $(s).value.trim();
  $('#chips').innerHTML = [...tabs.map(t => [t.dataset.k, t.textContent]).sort((a, b) => HEAT.includes(a[0]) - HEAT.includes(b[0])), ['flush', 'Power flush'], ['check', 'Heating health check'], ['service', 'Boiler service'], ['price', 'A price for a job']].map(([k, l]) => `<label><input type="radio" name="k" value="${k}"><span>${l}</span></label>`).join('');
  Object.assign(SAYS, { flush: 'I’d like a price for a power flush.', check: 'I’d like to book a heating health check.', service: 'I’d like to get the boiler serviced.', price: 'I’d like a price for a job.' });
  const message = () => {
    const k = form.elements.k.value, fuel = HEAT.includes(k) && form.elements.fuel.value, name = val('#name'), where = val('#where'); let more = val('#more');
    if (more) { more = more[0].toUpperCase() + more.slice(1); if (!/[.!?…]$/.test(more)) more += '.'; }
    return [`Hi${name ? `, ${name} here` : ''}${where ? `${name ? '' : ','} in ${where}` : ''}.`, SAYS[k] || 'There’s something wrong with the heating or plumbing.', fuel, more, 'Can you give me a ring when you’re free?'].filter(Boolean).join(' ');
  };
  const update = () => {
    const m = message(), k = form.elements.k.value; $('#msg').textContent = m; $('#fuelBox').hidden = !HEAT.includes(k);
    $('#note').textContent = k === 'burst' ? 'With a burst pipe, turn off the stopcock and ring. Don’t wait on a text.' : '';
    $('#send').href = `sms:${S.phoneIntl}?&body=${encodeURIComponent(m)}`;
    if (S.whatsapp) { $('#wa').hidden = false; $('#wa').href = `https://wa.me/${S.whatsapp}?text=${encodeURIComponent(m)}`; }
  };
  form.addEventListener('input', update);
  form.addEventListener('submit', e => e.preventDefault());
  $$('#send,#wa').forEach(a => a.addEventListener('click', e => { if (S.previewMode) { e.preventDefault(); $('#note').textContent = 'This is a preview, so nothing was sent. Once the site is launched, this opens your phone with the message ready to go.'; } }));
  $('#copy').addEventListener('click', async () => { try { await navigator.clipboard.writeText(message()); $('#note').textContent = 'Copied. Paste it into a text to ' + S.phoneDisplay + '.'; } catch { $('#note').textContent = 'Press and hold the blue message to copy it.'; } });
  const choose = k => { $(`#chips input[value="${k}"]`).checked = true; mute(); update(); };
  $('#sendThis').addEventListener('click', () => choose(now));
  $('#askFlush').addEventListener('click', () => choose('flush'));
  $('#askCheck').addEventListener('click', () => choose('check'));
  update();

  /* ---- menu, and the phone bar once the top is gone ---- */
  const menu = $('.menu'), nav = $('#nav');
  const open = v => { nav.classList.toggle('open', v); menu.setAttribute('aria-expanded', v); };
  menu.addEventListener('click', () => open(menu.getAttribute('aria-expanded') !== 'true'));
  nav.addEventListener('click', e => { if (e.target.closest('a')) open(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && nav.classList.contains('open')) { open(false); menu.focus(); } });
  new IntersectionObserver(([e]) => $('.bar').classList.toggle('up', !e.isIntersecting)).observe($('.hero .actions'));
})();
