{
  const PHONE = '+353876811414';
  const $ = id => document.getElementById(id);
  document.documentElement.classList.add('js');

  // Problem finder: the dots on the house and the buttons below it share one state
  const picks = document.querySelectorAll('[data-p]');
  const show = key => {
    document.querySelectorAll('article').forEach(a => a.classList.toggle('on', a.id === 'p-' + key));
    picks.forEach(b => b.setAttribute('aria-pressed', b.dataset.p === key));
  };
  picks.forEach(b => b.addEventListener('click', () => {
    show(b.dataset.p);
    if (b.classList.contains('dot')) $('answers').scrollIntoView({ block: 'nearest' });
  }));
  show('heat');

  // Text builder: composes an SMS on the visitor's own phone, nothing is sent or stored here
  const val = id => $(id).value.trim();
  const message = () => {
    const name = val('name'), where = val('where'), more = val('more');
    let t = 'Hi, ';
    if (name) t += `this is ${name}. `;
    t += `I’m looking for help with: ${$('what').value.toLowerCase()}.`;
    if (where) t += ` I’m in ${where}.`;
    if (more) t += `\n${more}`;
    return t;
  };
  const update = () => {
    $('preview').textContent = message();
    $('send').href = `sms:${PHONE}?&body=${encodeURIComponent(message())}`;
  };
  $('job').addEventListener('input', update);
  $('job').addEventListener('submit', e => { e.preventDefault(); location.href = $('send').href; });
  $('copy').addEventListener('click', async () => {
    let ok = true;
    try { await navigator.clipboard.writeText(message()); } catch { ok = false; }
    $('copy').textContent = ok ? 'Copied' : 'Select the text above';
    setTimeout(() => { $('copy').textContent = 'Copy text'; }, 2500);
  });
  update();
}
