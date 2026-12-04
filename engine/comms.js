/* engine/comms.js — 📣 COMUNICADOS en Khipus OS (2026-12-04, pedido de Fabrizio: «a cada persona que pone dinero le
   mando un email cada que yo diga, o le programo a un agente para mandarles»). Servidor: core/comms.py + comms_api.py.

   · Listas: nombre + «Nombre, correo» por línea + casilla de consentimiento (obligatoria para guardar contactos).
   · Agentes programados: «qué informar» + lista + día y hora → se aprueba con PIN; se pausa, se prueba o se borra.
   · Enviar una respuesta a una lista: desde el chat («mándalo a Inversionistas») → confirmación con PIN.
   Todo lo que guarda o envía pasa por window._tradeFetch (PIN). Bilingüe.
   API: window.KhipuComms = { open() } */
(function () {
  'use strict';
  var W = window, ov = null, data = { lists: [], programs: [] };
  var DAYS_ES = ['Lunes', 'Martes', 'Miércoles', 'Jueves', 'Viernes', 'Sábado', 'Domingo'];
  var DAYS_EN = ['Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday', 'Sunday'];

  function L(es, en) { try { return (W.LANG === 'en' || localStorage.getItem('eco_lang') === 'en') ? en : es; } catch (e) { return es; } }
  function owner() { try { var k = localStorage.getItem('kh_owner_key'); return k && k.length >= 16 ? k : ''; } catch (e) { return ''; } }
  function el(t, c, txt) { var n = document.createElement(t); if (c) n.className = c; if (txt != null) n.textContent = txt; return n; }
  function toast(kind, title, body) { try { W.KhipuToast.show({ kind: kind, title: title, body: body || '' }); } catch (e) {} }
  function api(path, body) {
    var url = (W.BASE || '') + '/api/comms' + path;
    if (!body) return fetch(url, { cache: 'no-store', headers: { 'X-Khipu-Owner': owner() } }).then(function (r) { return r.json(); });
    var opts = { method: 'POST', headers: { 'Content-Type': 'application/json', 'X-Khipu-Owner': owner() }, body: JSON.stringify(body) };
    return (W._tradeFetch ? W._tradeFetch(url, opts, true) : fetch(url, opts)).then(function (r) {
      return r.json().then(function (d) { if (!r.ok) throw new Error((d && d.error) || ('HTTP ' + r.status)); return d; });
    });
  }
  // la hora se elige en hora LOCAL y se guarda en UTC
  function toUtc(h) { return ((h + new Date().getTimezoneOffset() / 60) % 24 + 24) % 24; }
  function toLocal(h) { return ((h - new Date().getTimezoneOffset() / 60) % 24 + 24) % 24; }
  function when(p) {
    var days = L('es', 'en') === 'en' ? DAYS_EN : DAYS_ES, h = Math.round(toLocal(p.hour_utc));
    return (p.weekday == null ? L('Todos los días', 'Every day') : days[p.weekday]) + ' · ' + (h < 10 ? '0' : '') + h + ':00';
  }

  function close() { if (ov && ov.parentNode) ov.parentNode.removeChild(ov); ov = null; }

  function listForm(lst) {
    lst = lst || { name: '', members: [], consent: false };
    var box = el('div', 'kcm-form');
    var name = el('input', 'kcm-in'); name.placeholder = L('Nombre de la lista (ej. Inversionistas)', 'List name (e.g. Investors)'); name.value = lst.name;
    var mem = el('textarea', 'kcm-in kcm-ta'); mem.placeholder = L('Una persona por línea: Nombre, correo', 'One person per line: Name, email');
    mem.value = (lst.members || []).map(function (m) { return (m.name ? m.name + ', ' : '') + m.email; }).join('\n');
    var lab = el('label', 'kcm-check'), cb = el('input'); cb.type = 'checkbox'; cb.checked = !!lst.consent;
    lab.appendChild(cb); lab.appendChild(el('span', null, L('Confirmo que estas personas aceptaron recibir mis informes.', 'I confirm these people agreed to receive my reports.')));
    var save = el('button', 'kcm-btn', L('Guardar lista', 'Save list')); save.type = 'button';
    save.addEventListener('click', function () {
      api('/lists', { id: lst.id, name: name.value, members: mem.value, consent: cb.checked }).then(function () {
        toast('success', L('Lista guardada', 'List saved'), name.value); refresh();
      }).catch(function (e) { toast('error', L('No se guardó', 'Not saved'), e.message); });
    });
    [name, mem, lab, save].forEach(function (n) { box.appendChild(n); });
    return box;
  }

  function programForm(p) {
    p = p || { name: '', question: '', weekday: 0, hour_utc: toUtc(8), list_id: (data.lists[0] || {}).id };
    var box = el('div', 'kcm-form');
    var name = el('input', 'kcm-in'); name.placeholder = L('Nombre (es el asunto del correo)', 'Name (it is the email subject)'); name.value = p.name;
    var q = el('textarea', 'kcm-in kcm-ta'); q.placeholder = L('¿Qué quieres que Khipu informe? Ej.: Resumen semanal de Nvidia, TSMC y el sector chips, con riesgos y mi recomendación.',
      'What should Khipu report? E.g.: Weekly summary of Nvidia, TSMC and chips, with risks and my recommendation.'); q.value = p.question;
    var row = el('div', 'kcm-row');
    var ls = el('select', 'kcm-in'); data.lists.forEach(function (l) { var o = el('option', null, l.name + ' (' + l.count + ')'); o.value = l.id; if (l.id === p.list_id) o.selected = true; ls.appendChild(o); });
    var day = el('select', 'kcm-in'); var od = el('option', null, L('Todos los días', 'Every day')); od.value = 'daily'; day.appendChild(od);
    (L('es', 'en') === 'en' ? DAYS_EN : DAYS_ES).forEach(function (d, i) { var o = el('option', null, d); o.value = String(i); if (p.weekday === i) o.selected = true; day.appendChild(o); });
    if (p.weekday == null) od.selected = true;
    var hr = el('select', 'kcm-in'); for (var h = 0; h < 24; h++) { var oh = el('option', null, (h < 10 ? '0' : '') + h + ':00'); oh.value = String(h); if (Math.round(toLocal(p.hour_utc)) === h) oh.selected = true; hr.appendChild(oh); }
    [ls, day, hr].forEach(function (n) { row.appendChild(n); });
    var save = el('button', 'kcm-btn', L('Aprobar agente (PIN)', 'Approve agent (PIN)')); save.type = 'button';
    save.addEventListener('click', function () {
      api('/programs', { id: p.id, name: name.value, question: q.value, list_id: ls.value, weekday: day.value === 'daily' ? null : +day.value,
        hour_utc: Math.round(toUtc(+hr.value)), lang: L('es', 'en'), status: p.status || 'active' }).then(function () {
        toast('success', L('Agente aprobado', 'Agent approved'), L('Enviará solo en la fecha elegida. Puedes pausarlo cuando quieras.', 'It will send on schedule. You can pause it anytime.')); refresh();
      }).catch(function (e) { toast('error', L('No se guardó', 'Not saved'), e.message); });
    });
    [name, q, row, el('small', 'kcm-note', L('Antes de enviar, si el informe trae una cifra sin verificar, el agente NO envía y te avisa aquí.',
      'Before sending, if the report has an unverified figure, the agent does NOT send and tells you here.')), save].forEach(function (n) { box.appendChild(n); });
    return box;
  }

  function render() {
    var body = ov && ov.querySelector('.kcm-body'); if (!body) return;
    body.textContent = '';
    if (!data.connectors) body.appendChild(el('p', 'kcm-note', L('Para enviar, conecta tu Gmail en 🧩 Conectores.', 'To send, connect your Gmail in 🧩 Connectors.')));
    body.appendChild(el('h4', null, L('Tus listas', 'Your lists')));
    data.lists.forEach(function (l) {
      var r = el('div', 'kcm-item'); r.appendChild(el('b', null, l.name));
      r.appendChild(el('span', 'kcm-note', l.count + L(' personas', ' people') + (l.consent ? ' · ✅ ' + L('consentimiento', 'consent') : '')));
      var ed = el('button', 'kcm-x', L('Editar', 'Edit')), del = el('button', 'kcm-x', L('Borrar', 'Delete')); ed.type = del.type = 'button';
      ed.addEventListener('click', function () { r.appendChild(listForm(l)); });
      del.addEventListener('click', function () {
        W.KhipuToast.confirm({ title: L('¿Borrar la lista «', 'Delete the list "') + l.name + L('»?', '"?'), body: L('También se borran sus agentes programados.', 'Its scheduled agents are deleted too.'),
          confirmLabel: L('Borrar', 'Delete'), cancelLabel: L('Cancelar', 'Cancel') }).then(function (ok) {
          if (ok) api('/lists/' + encodeURIComponent(l.id) + '/delete', {}).then(refresh).catch(function (e) { toast('error', L('No se borró', 'Not deleted'), e.message); });
        });
      });
      r.appendChild(ed); r.appendChild(del); body.appendChild(r);
    });
    var nl = el('button', 'kcm-x', '＋ ' + L('Nueva lista', 'New list')); nl.type = 'button';
    nl.addEventListener('click', function () { nl.replaceWith(listForm()); }); body.appendChild(nl);

    body.appendChild(el('h4', null, L('Agentes programados', 'Scheduled agents')));
    data.programs.forEach(function (p) {
      var lst = data.lists.filter(function (l) { return l.id === p.list_id; })[0];
      var r = el('div', 'kcm-item'); r.appendChild(el('b', null, (p.status === 'active' ? '🟢 ' : '⏸ ') + p.name));
      r.appendChild(el('span', 'kcm-note', when(p) + ' → ' + (lst ? lst.name : '?')));
      var lr = p.last_result;
      if (lr) r.appendChild(el('span', 'kcm-note', lr.ok ? '✅ ' + L('Último envío a ', 'Last sent to ') + lr.recipients + L(' personas', ' people') : '⚠ ' + (lr.error || '')));
      var run = el('button', 'kcm-x', L('Probar ahora', 'Run now')), pause = el('button', 'kcm-x', p.status === 'active' ? L('Pausar', 'Pause') : L('Reanudar', 'Resume')),
        del = el('button', 'kcm-x', L('Borrar', 'Delete'));
      [run, pause, del].forEach(function (b) { b.type = 'button'; r.appendChild(b); });
      run.addEventListener('click', function () {
        W.KhipuToast.confirm({ title: L('¿Enviar ahora a ', 'Send now to ') + (lst ? lst.name : '?') + '?', body: L('Es un envío real a toda la lista.', 'This is a real send to the whole list.'),
          confirmLabel: L('Enviar', 'Send'), cancelLabel: L('Cancelar', 'Cancel') }).then(function (ok) {
          if (!ok) return;
          toast('info', L('Preparando el informe…', 'Preparing the report…'), p.name);
          api('/programs/' + encodeURIComponent(p.id) + '/run', {}).then(function (res) {
            if (res.ok) toast('success', L('Enviado', 'Sent'), res.recipients + L(' personas', ' people')); else toast('warn', L('No se envió', 'Not sent'), res.error);
            refresh();
          }).catch(function (e) { toast('error', L('No se envió', 'Not sent'), e.message); });
        });
      });
      pause.addEventListener('click', function () {
        api('/programs', Object.assign({}, p, { status: p.status === 'active' ? 'paused' : 'active' })).then(refresh).catch(function (e) { toast('error', '', e.message); });
      });
      del.addEventListener('click', function () { api('/programs/' + encodeURIComponent(p.id) + '/delete', {}).then(refresh).catch(function (e) { toast('error', '', e.message); }); });
      body.appendChild(r);
    });
    if (data.lists.length) {
      var np = el('button', 'kcm-x', '＋ ' + L('Programar un agente', 'Schedule an agent')); np.type = 'button';
      np.addEventListener('click', function () { np.replaceWith(programForm()); }); body.appendChild(np);
    } else body.appendChild(el('p', 'kcm-note', L('Primero crea una lista.', 'Create a list first.')));
    body.appendChild(el('p', 'kcm-note', L('Para mandar una respuesta ya hecha, pídelo en el chat: «mándalo a Inversionistas». Todo envío lleva el pie «responde BAJA para no recibir más» y va en copia oculta.',
      'To send an answer you already have, ask in the chat: "send it to Investors". Every email goes BCC with a "reply STOP" footer.')));
  }

  function refresh() {
    return api('').then(function (d) {
      if (d && d.error) throw new Error(d.error);
      data = d || data; render();
    }).catch(function (e) { var b = ov && ov.querySelector('.kcm-body'); if (b) b.textContent = e.message; });
  }

  function open() {
    css(); close();
    ov = el('div', 'kcm-ov');
    var box = el('div', 'kcm-box kos-themed'), head = el('div', 'kcm-head');
    head.appendChild(el('b', null, '📣 ' + L('Comunicados', 'Communications')));
    var x = el('button', 'kcm-x', '✕'); x.type = 'button'; x.addEventListener('click', close); head.appendChild(x);
    box.appendChild(head); box.appendChild(el('div', 'kcm-body', L('Cargando…', 'Loading…')));
    ov.appendChild(box); ov.addEventListener('click', function (e) { if (e.target === ov) close(); });
    document.body.appendChild(ov);
    refresh();
  }

  var _css = false;
  function css() {
    if (_css) return; _css = true;
    var s = el('style');
    s.textContent = '.kcm-ov{position:fixed;inset:0;z-index:7700;background:rgba(0,0,0,.45);display:flex;align-items:center;justify-content:center;padding:16px}' +
      '.kcm-box{width:min(620px,100%);max-height:88vh;overflow:auto;background:var(--os-surface,#16171c);color:var(--os-ink,#eee);border:1px solid var(--os-line,rgba(255,255,255,.12));border-radius:16px;padding:16px}' +
      '.kcm-head{display:flex;align-items:center;margin-bottom:8px}.kcm-head b{flex:1;font-size:16px}.kcm-body h4{margin:14px 0 6px}' +
      '.kcm-item{display:flex;flex-wrap:wrap;gap:6px 10px;align-items:center;padding:8px 0;border-bottom:1px solid var(--os-line,rgba(255,255,255,.1))}.kcm-item b{flex:1 1 100%}' +
      '.kcm-note{opacity:.72;font-size:12.5px}.kcm-form{display:flex;flex-direction:column;gap:8px;width:100%;margin:8px 0}' +
      '.kcm-in{font:inherit;padding:7px 10px;border-radius:10px;border:1px solid var(--os-line,rgba(255,255,255,.2));background:transparent;color:inherit}' +
      '.kcm-ta{min-height:90px;resize:vertical}.kcm-row{display:flex;gap:8px;flex-wrap:wrap}.kcm-row .kcm-in{flex:1}.kcm-check{display:flex;gap:8px;align-items:flex-start;font-size:13px}' +
      '.kcm-x,.kcm-btn{font:600 13px inherit;border-radius:999px;padding:6px 12px;border:1px solid var(--os-line,rgba(255,255,255,.2));background:transparent;color:inherit;cursor:pointer}' +
      '.kcm-btn{background:var(--os-accent,#2F6BEA);color:#fff;border-color:transparent;align-self:flex-start}';
    document.head.appendChild(s);
  }

  W.KhipuComms = { open: open, _toUtc: toUtc, _toLocal: toLocal };
})();
