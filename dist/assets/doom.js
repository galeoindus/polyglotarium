/* Doom — retrieval assistant over the Polyglotarium library.
   No model call: it scores every section of every document against the
   question, shows the passages it matched, and links each one. */

(function () {
  'use strict';

  var STOP = ('a an and are as at be been but by can could do does for from had has have how i if in into is it its ' +
    'me my no not of on or our so than that the their them then there these they this to too was we were what when ' +
    'where which while who why will with you your').split(' ');

  var index = null;          // [{t,d,href,k,x,lx,tokens}]
  var postings = null;       // token -> [itemIndex]
  var idf = null;
  var loading = null;

  var thread = document.getElementById('doomThread');
  var form = document.getElementById('doomForm');
  var input = document.getElementById('doomInput');
  var sourceList = document.getElementById('doomSourcesList');
  var sourcePane = document.querySelector('.sources');
  var sourcesBtn = document.getElementById('doomSources');
  var clearBtn = document.getElementById('doomClear');
  var filter = document.getElementById('railFilter');

  // Small, transparent Hindi-to-English query bridge. The corpus is authored in
  // English; these aliases let Hindi-speaking readers reach the same local pages.
  // This is query normalization, not translation or an external service.
  var HINDI_TERMS = {
    'भाषा':'language', 'भाषाएं':'languages', 'भाषाओं':'languages',
    'प्रोग्रामिंग':'programming', 'कोड':'code', 'कोडिंग':'coding',
    'त्रुटि':'error', 'एरर':'error', 'समस्या':'problem issue', 'दिक्कत':'issue problem',
    'कंपाइलर':'compiler', 'कम्पाइलर':'compiler', 'इंस्टॉल':'install', 'स्थापित':'install',
    'चलाना':'run execute', 'रन':'run', 'फंक्शन':'function', 'फ़ंक्शन':'function',
    'क्लास':'class', 'मेमोरी':'memory', 'सुरक्षा':'security', 'टेस्ट':'test testing',
    'परीक्षण':'test testing', 'उदाहरण':'example', 'लाइब्रेरी':'library',
    'फ्रेमवर्क':'framework', 'पैकेज':'package', 'संस्करण':'version',
    'जावा':'java', 'पायथन':'python', 'रस्ट':'rust', 'गो':'go',
    'जावास्क्रिप्ट':'javascript', 'टाइपस्क्रिप्ट':'typescript', 'सीप्लसप्लस':'cpp',
    'सीशार्प':'csharp', 'डेटाबेस':'database', 'सर्वर':'server', 'वेबसाइट':'website',
    'कैसे':'how', 'क्या':'what', 'क्यों':'why', 'कब':'when', 'कहाँ':'where'
  };

  function tokens(text) {
    var raw = String(text || '').toLowerCase();
    var aliases = [];
    Object.keys(HINDI_TERMS).forEach(function (term) {
      if (raw.indexOf(term) !== -1) aliases.push(HINDI_TERMS[term]);
    });
    return (raw + ' ' + aliases.join(' '))
      .replace(/[^a-z0-9_+#.\-\s]/g, ' ')
      .split(/\s+/)
      .filter(function (w, i, all) { return w.length > 1 && STOP.indexOf(w) === -1 && all.indexOf(w) === i; });
  }

  function load() {
    if (loading) return loading;
    loading = fetch('../data/library.json')
      .then(function (r) { return r.json(); })
      .then(function (data) {
        index = data.items || [];
        postings = Object.create(null);
        idf = Object.create(null);
        index.forEach(function (item, i) {
          item.lx = (item.t + ' ' + item.d + ' ' + item.x).toLowerCase();
          var seen = Object.create(null);
          tokens(item.t + ' ' + item.d + ' ' + item.x).forEach(function (w) {
            if (seen[w]) return;
            seen[w] = 1;
            (postings[w] || (postings[w] = [])).push(i);
          });
        });
        var N = index.length || 1;
        Object.keys(postings).forEach(function (w) {
          idf[w] = Math.log(1 + N / postings[w].length);
        });
        return index;
      })
      .catch(function () { index = []; postings = {}; idf = {}; return []; });
    return loading;
  }

  function score(query) {
    var qs = tokens(query);
    if (!qs.length) return [];
    var acc = Object.create(null);
    qs.forEach(function (w) {
      var list = postings[w];
      if (!list) return;
      var weight = idf[w] || 1;
      list.forEach(function (i) {
        acc[i] = (acc[i] || 0) + weight;
      });
    });
    // exact phrase bonus
    var phrase = query.trim().toLowerCase();
    var qset = Object.create(null);
    qs.forEach(function (w) { qset[w] = 1; });
    var out = [];
    Object.keys(acc).forEach(function (i) {
      var item = index[i];
      var s = acc[i];
      var title = String(item.t || '').toLowerCase();
      var desc = String(item.d || '').toLowerCase();
      qs.forEach(function (w) {
        // weight by rarity: a common word such as the language name must not
        // outrank a rare one such as "borrow" just because it is in the title
        var weight = idf[w] || 1;
        if (title.indexOf(w) !== -1) s += 2.6 * weight;
        if (desc.indexOf(w) !== -1) s += 0.8 * weight;
      });
      if (title.indexOf(phrase) !== -1) s += 14;
      if (desc.indexOf(phrase) !== -1) s += 8;
      if (item.lx.indexOf(phrase) !== -1) s += 6;
      if (item.k === 'language' || item.k === 'reference') s += 2.5;
      if (item.k === 'rule') s += 0.5;
      // coverage: a section that contains more of the question's distinct words
      // is more likely to be the one that answers it
      var hits = 0;
      qs.forEach(function (w) { if (item.lx.indexOf(w) !== -1) hits += 1; });
      s += hits * 4;
      s += (hits / qs.length) * 8;
      out.push({ item: item, score: s });
    });
    out.sort(function (a, b) { return b.score - a.score; });
    return out.slice(0, 5);
  }

  function snippet(item, query) {
    var text = item.x || '';
    var qs = tokens(query);
    var at = -1;
    for (var i = 0; i < qs.length && at === -1; i++) {
      at = text.toLowerCase().indexOf(qs[i]);
    }
    if (at === -1) at = 0;
    var start = Math.max(0, at - 140);
    var end = Math.min(text.length, at + 260);
    if (start > 0) {
      var sp = text.indexOf(' ', start);
      if (sp !== -1 && sp < at) start = sp + 1;
    }
    if (end < text.length) {
      var ep = text.lastIndexOf(' ', end);
      if (ep > at) end = ep;
    }
    var piece = text.slice(start, end).replace(/\s+/g, ' ').trim();
    if (start > 0) piece = '… ' + piece;
    if (end < text.length) piece = piece + ' …';
    return piece;
  }

  function highlight(text, query) {
    var out = text;
    tokens(query).slice(0, 6).forEach(function (w) {
      try {
        out = out.replace(new RegExp('(' + w.replace(/[.*+?^${}()|[\]\\]/g, '\\$&') + ')', 'gi'), '<mark>$1</mark>');
      } catch (e) { /* ignore */ }
    });
    return out;
  }

  function el(tag, cls, html) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (html != null) n.innerHTML = html;
    return n;
  }

  function renderSources(results, query) {
    sourceList.innerHTML = '';
    if (!results.length) {
      sourceList.appendChild(el('p', 'sources-empty', 'No passage matched. Try fewer words, or the exact error text.'));
      return;
    }
    results.forEach(function (r, i) {
      var a = el('a', 'source-row');
      a.href = '..' + r.item.href;
      a.innerHTML = '<span class="cite">' + (i + 1) + '</span>' +
        '<b>' + r.item.t + '</b>' +
        '<small>' + (r.item.d || r.item.k) + '</small>' +
        '<p>' + highlight(escapeHtml(snippet(r.item, query)), query) + '</p>';
      sourceList.appendChild(a);
    });
  }

  function ask(query) {
    if (!query || !query.trim()) return;
    var q = query.trim();

    var userTurn = el('div', 'turn turn-user');
    userTurn.appendChild(el('p', null, escapeHtml(q)));
    thread.appendChild(userTurn);

    var turn = el('div', 'turn');
    turn.appendChild(el('div', 'answer', '<p class="doom-thinking">Searching ' + (index ? index.length : 0) + ' sections…</p>'));
    thread.appendChild(turn);
    turn.scrollIntoView({ behavior: 'smooth', block: 'end' });

    load().then(function () {
      var results = score(q);
      var box = turn.querySelector('.answer');
      if (!results.length) {
        box.innerHTML = '<p>Nothing in the library matches <b>' + escapeHtml(q) + '</b>.</p>' +
          '<p>The index covers every language reference, playbook, defect rule and doc page on this site, so this is a real miss rather than a ranking problem. Try the exact error text, or a language name.</p>';
        renderSources([], q);
        return;
      }
      var extracted = extractAnswer(results, q);
      var html = '<section class="doom-extract"><h2>What the library says</h2>' +
        (extracted.length ? '<p class="doom-extract-note">A short extractive answer assembled only from matching passages. Each sentence links to its source.</p><ol>' +
          extracted.map(function (entry) { return '<li>' + highlight(escapeHtml(entry.text), q) + ' <a class="cite" href="..' + results[entry.source].item.href + '" aria-label="Open source ' + (entry.source + 1) + '">' + (entry.source + 1) + '</a></li>'; }).join('') + '</ol>' :
          '<p>Relevant sections were found, but they do not contain a complete sentence that directly answers this wording. Review the source passages below.</p>') + '</section>' +
        '<p class="doom-lead">' + results.length + ' relevant passage' + (results.length === 1 ? '' : 's') + ' found for <b>' + escapeHtml(q) + '</b>.</p>';
      results.forEach(function (r, i) {
        html += '<div class="doom-hit">' +
          '<h3><a href="..' + r.item.href + '">' + escapeHtml(r.item.t) + '</a>' +
          '<span class="cite">' + (i + 1) + '</span></h3>' +
          '<p class="doom-where">' + escapeHtml(r.item.d || r.item.k) + '</p>' +
          '<p>' + highlight(escapeHtml(snippet(r.item, q)), q) + '</p>' +
          '<a class="doom-open" href="..' + r.item.href + '">Open this page</a>' +
          '</div>';
      });
      html += '<div class="answer-meta"><span class="source-chip" id="doomChip">' + results.length +
        ' source' + (results.length === 1 ? '' : 's') + '</span><span>Retrieved from the library files · no model call</span></div>';
      box.innerHTML = html;
      renderSources(results, q);
      if (sourcePane && getComputedStyle(sourcePane).display === 'none') {
        sourcePane.style.display = '';
        if (sourcesBtn) sourcesBtn.setAttribute('aria-pressed', 'true');
      }
      var chip = box.querySelector('#doomChip');
      if (chip) chip.addEventListener('click', function () {
        if (sourcePane) sourcePane.scrollTop = 0;
      });
    });
  }

  // Extract the strongest complete sentences from retrieved local passages.
  // Every displayed sentence points to its source; Doom never invents a bridge.
  function extractAnswer(results, query) {
    var qs = tokens(query);
    var candidates = [];
    results.forEach(function (result, resultIndex) {
      var item = result.item;
      String(item.x || '').replace(/\r/g, '').split(/(?<=[.!?])\s+|\n{2,}/).forEach(function (sentence) {
        var clean = sentence.replace(/\s+/g, ' ').trim();
        if (clean.length < 45 || clean.length > 420) return;
        var lower = clean.toLowerCase();
        var hits = 0;
        qs.forEach(function (word) { if (lower.indexOf(word) !== -1) hits += 1; });
        if (!hits) return;
        candidates.push({ text: clean, source: resultIndex, score: hits * 3 + hits / Math.max(1, qs.length) * 5 + (result.score || 0) * 0.03 });
      });
    });
    candidates.sort(function (a, b) { return b.score - a.score; });
    var selected = [];
    candidates.forEach(function (candidate) {
      if (selected.length >= 4) return;
      var normalized = candidate.text.toLowerCase().replace(/[^a-z0-9]+/g, ' ').trim();
      if (selected.some(function (entry) { return entry.normalized === normalized || entry.text.toLowerCase().indexOf(normalized) !== -1 || normalized.indexOf(entry.normalized) !== -1; })) return;
      selected.push({ text: candidate.text, source: candidate.source, normalized: normalized });
    });
    return selected;
  }

  function escapeHtml(s) {
    return String(s).replace(/[&<>"']/g, function (c) {
      return ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c];
    });
  }

  if (form && input && thread) {
    form.addEventListener('submit', function (e) {
      e.preventDefault();
      var q = input.value;
      input.value = '';
      input.style.height = '';
      ask(q);
    });
    input.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) {
        e.preventDefault();
        form.dispatchEvent(new Event('submit', { cancelable: true }));
      }
    });
    input.addEventListener('input', function () {
      input.style.height = 'auto';
      input.style.height = Math.min(input.scrollHeight, 140) + 'px';
    });
  }

  document.querySelectorAll('.ask-chip').forEach(function (b) {
    b.addEventListener('click', function () {
      if (input) input.value = b.getAttribute('data-q') || '';
      ask(b.getAttribute('data-q') || '');
      if (input) input.value = '';
    });
  });

  if (clearBtn) {
    clearBtn.addEventListener('click', function () {
      location.reload();
    });
  }

  if (sourcesBtn && sourcePane) {
    sourcesBtn.addEventListener('click', function () {
      var hidden = getComputedStyle(sourcePane).display === 'none';
      sourcePane.style.display = hidden ? '' : 'none';
      sourcesBtn.setAttribute('aria-pressed', hidden ? 'true' : 'false');
    });
  }

  if (filter) {
    filter.addEventListener('input', function () {
      var q = filter.value.toLowerCase();
      document.querySelectorAll('.rail-item').forEach(function (a) {
        a.style.display = a.textContent.toLowerCase().indexOf(q) === -1 ? 'none' : '';
      });
    });
  }

  load();
})();
