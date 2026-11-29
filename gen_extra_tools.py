# -*- coding: utf-8 -*-
import os, sys, json
sys.path.insert(0, os.path.dirname(__file__))
from site_lib import TOOL_PAGE, write, ASSET_V

ROOT = os.path.normpath(os.path.join(os.path.dirname(__file__), ".."))
DEPTH = "../"

DZ_SVG = '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M12 3v12"/><path d="M7 8l5-5 5 5"/><path d="M4 17v2a2 2 0 002 2h12a2 2 0 002-2v-2"/></svg>'
PDFLIB = '<script src="https://cdnjs.cloudflare.com/ajax/libs/pdf-lib/1.17.1/pdf-lib.min.js"></script>'
FU = '<script src="../js/file-utils.js?v=%s"></script>' % ASSET_V


def crumb(cat_label, tool_label):
    return f'<p class="breadcrumb"><a href="../index.html">Home</a> / <a href="index.html">{cat_label}</a> / {tool_label}</p>'


def head(tag, title, desc):
    return f'<span class="tag">{tag}</span>\n    <h1>{title}</h1>\n    <p>{desc}</p>'


def emit(folder, slug, title, desc, active, body, script):
    write(os.path.join(ROOT, folder, slug), TOOL_PAGE(
        title=title, description=desc, canonical_path=f"{folder}/{slug}",
        depth=DEPTH, active=active, body=body, slug=slug, foot_scripts=script))


# =====================================================================
# 1. WORD COUNTER
# =====================================================================
def gen_word_counter():
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('Student Tools', 'Word Counter')}
    <div class="tool-head">
      {head('Text', 'Word Counter', 'Count words, characters, sentences and paragraphs as you type, with reading time and a word-limit tracker.')}
    </div>
    <div class="grid-2">
      <div class="panel">
        <div class="field">
          <label for="text">Your text</label>
          <textarea id="text" class="textarea-lg" placeholder="Type or paste your text here&hellip;"></textarea>
        </div>
        <div class="row">
          <div class="field">
            <label for="limit-type">Limit type</label>
            <select id="limit-type"><option value="words">Words</option><option value="chars">Characters</option></select>
          </div>
          <div class="field">
            <label for="limit">Limit (optional)</label>
            <input type="number" id="limit" min="1" placeholder="e.g. 500">
          </div>
        </div>
        <p class="limit-msg" id="limit-msg" aria-live="polite" aria-atomic="true"></p>
        <div class="btn-row"><button type="button" class="btn btn-outline" id="clear-btn">Clear text</button></div>
        <p class="note">Your text is counted in your browser and is never sent anywhere.</p>
      </div>
      <div>
        <div class="panel">
          <div class="stat-grid" role="group" aria-label="Text statistics">
            <div class="stat"><span class="stat-num" id="s-words">0</span><span class="stat-label">Words</span></div>
            <div class="stat"><span class="stat-num" id="s-chars">0</span><span class="stat-label">Characters</span></div>
            <div class="stat"><span class="stat-num" id="s-chars-ns">0</span><span class="stat-label">Characters (no spaces)</span></div>
            <div class="stat"><span class="stat-num" id="s-sentences">0</span><span class="stat-label">Sentences</span></div>
            <div class="stat"><span class="stat-num" id="s-paragraphs">0</span><span class="stat-label">Paragraphs</span></div>
            <div class="stat"><span class="stat-num" id="s-reading">0 sec</span><span class="stat-label">Reading time</span></div>
            <div class="stat"><span class="stat-num" id="s-speaking">0 sec</span><span class="stat-label">Speaking time</span></div>
          </div>
        </div>
        <div class="panel" style="margin-top:16px">
          <h2 class="panel-title">Most-used words</h2>
          <ol class="kw-list" id="kw-list"></ol>
          <p class="note" id="kw-note">Words that appear at least twice show up here.</p>
        </div>
      </div>
    </div>
  </div>
</main>
"""
    script = r"""<script>
(function(){
  var STOP = new Set(('the and for are but not you all any can had her was one our out has his how its may new now old see two way who did get let say she too use that with have this will your from they know want been were what when which their there about would these other into than them then some could just like more also only over such even most make very much while where after before because being between both each same through under until upon').split(' '));

  function fmtTime(sec){
    if (sec < 1) return '0 sec';
    if (sec < 60) return sec + ' sec';
    var m = Math.floor(sec / 60), s = sec % 60;
    return s ? (m + ' min ' + s + ' sec') : (m + ' min');
  }

  function analyze(text){
    var trimmed = text.trim();
    var words = trimmed ? (trimmed.match(/\S+/g) || []) : [];
    var wc = words.length;
    var chars = Array.from(text).length;
    var charsNoSpace = Array.from(text.replace(/\s/g, '')).length;
    var sentences = 0;
    if (trimmed) {
      sentences = trimmed.replace(/([.!?]+)(\s+|$)/g, '$1\u0001').split('\u0001').filter(function(s){ return /\S/.test(s); }).length;
    }
    var paragraphs = trimmed ? trimmed.split(/\n\s*\n/).filter(function(p){ return /\S/.test(p); }).length : 0;
    var tokens = text.toLowerCase().match(/[\p{L}\p{N}][\p{L}\p{N}'\u2019-]*/gu) || [];
    var counts = new Map();
    tokens.forEach(function(t){
      t = t.replace(/^[-'\u2019]+|[-'\u2019]+$/g, '');
      if (t.length < 3 || STOP.has(t) || /^\d+$/.test(t)) return;
      counts.set(t, (counts.get(t) || 0) + 1);
    });
    var keywords = Array.from(counts.entries())
      .filter(function(e){ return e[1] >= 2; })
      .sort(function(a, b){ return b[1] - a[1]; })
      .slice(0, 5)
      .map(function(e){ return { word: e[0], count: e[1], pct: Math.round(e[1] / wc * 1000) / 10 }; });
    return {
      words: wc, chars: chars, charsNoSpace: charsNoSpace, sentences: sentences, paragraphs: paragraphs,
      readingSec: Math.round(wc / 225 * 60), speakingSec: Math.round(wc / 130 * 60), keywords: keywords
    };
  }

  var el = document.getElementById('text');
  var limit = document.getElementById('limit');
  var limitType = document.getElementById('limit-type');
  var msg = document.getElementById('limit-msg');
  var kwList = document.getElementById('kw-list');
  var kwNote = document.getElementById('kw-note');
  function set(id, v){ document.getElementById(id).textContent = v; }

  function render(){
    var r = analyze(el.value);
    set('s-words', r.words.toLocaleString());
    set('s-chars', r.chars.toLocaleString());
    set('s-chars-ns', r.charsNoSpace.toLocaleString());
    set('s-sentences', r.sentences.toLocaleString());
    set('s-paragraphs', r.paragraphs.toLocaleString());
    set('s-reading', fmtTime(r.readingSec));
    set('s-speaking', fmtTime(r.speakingSec));

    var lim = parseInt(limit.value, 10);
    if (lim > 0) {
      var isWords = limitType.value === 'words';
      var used = isWords ? r.words : r.chars;
      var unit = isWords ? 'word' : 'character';
      var diff = lim - used;
      if (diff >= 0) { msg.textContent = diff + ' ' + unit + (diff === 1 ? '' : 's') + ' remaining'; msg.className = 'limit-msg'; }
      else { msg.textContent = (-diff) + ' ' + unit + (diff === -1 ? '' : 's') + ' over the limit'; msg.className = 'limit-msg over'; }
    } else { msg.textContent = ''; msg.className = 'limit-msg'; }

    kwList.innerHTML = '';
    r.keywords.forEach(function(k){
      var li = document.createElement('li');
      li.textContent = k.word;
      var span = document.createElement('span');
      span.className = 'kw-count';
      span.textContent = k.count + '\u00d7 \u00b7 ' + k.pct + '%';
      li.appendChild(span);
      kwList.appendChild(li);
    });
    kwNote.style.display = r.keywords.length ? 'none' : 'block';
  }

  el.addEventListener('input', render);
  limit.addEventListener('input', render);
  limitType.addEventListener('change', render);
  document.getElementById('clear-btn').addEventListener('click', function(){ el.value = ''; render(); el.focus(); });
  render();
})();
</script>
"""
    emit("student-tools", "word-counter.html",
         "Word Counter Online \u2014 Words, Characters &amp; Reading Time | Toolpeg",
         "Count words, characters, sentences and paragraphs as you type, with reading time, a word-limit tracker and your most-used words. Free and private.",
         "student", body, script)


# =====================================================================
# 2. CGPA <-> PERCENTAGE
# =====================================================================
def gen_cgpa_percentage():
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('Student Tools', 'CGPA to Percentage Calculator')}
    <div class="tool-head">
      {head('Grades', 'CGPA to Percentage Calculator', 'Convert CGPA to percentage, or percentage back to CGPA, using the formula your institution publishes.')}
    </div>
    <div class="grid-2">
      <div class="panel">
        <div class="field">
          <label for="dir">Convert</label>
          <select id="dir"><option value="toPct">CGPA to percentage</option><option value="toCgpa">Percentage to CGPA</option></select>
        </div>
        <div class="field">
          <label for="method">Formula</label>
          <select id="method">
            <option value="95">CGPA &times; 9.5 (10-point scale)</option>
            <option value="prop">Proportional: CGPA &divide; scale &times; 100</option>
            <option value="custom">Custom multiplier</option>
          </select>
        </div>
        <div class="field" id="scale-wrap" style="display:none">
          <label for="scale">Maximum CGPA of your scale</label>
          <input type="number" id="scale" value="4" min="1" step="0.1">
        </div>
        <div class="field" id="mult-wrap" style="display:none">
          <label for="mult">Multiplier</label>
          <input type="number" id="mult" value="9.5" min="0.01" step="0.01">
        </div>
        <div class="field">
          <label for="val" id="val-label">CGPA</label>
          <input type="number" id="val" value="8.4" min="0" step="0.01">
        </div>
      </div>
      <div class="panel">
        <div class="result-box" aria-live="polite">
          <span class="label" id="res-label">Percentage</span>
          <div class="big" id="res-big">&mdash;</div>
          <div class="sub" id="res-sub"></div>
        </div>
        <p class="note">Universities and boards use different conversion rules, and some publish a slab table instead of a formula. Use the method your institution specifies &mdash; this result is only as accurate as the formula you pick.</p>
      </div>
    </div>
  </div>
</main>
"""
    script = r"""<script>
(function(){
  function round2(x){ return Math.round(x * 100) / 100; }
  function fmt(x){ return String(round2(x)); }

  // Pure conversion logic. Returns {ok:true,value,formula,warning?} or {ok:false,message}.
  function convert(dir, method, val, scale, mult){
    if (!isFinite(val)) return { ok: false, message: '' };
    if (val < 0) return { ok: false, message: 'Enter a value of 0 or more.' };
    if (method === 'prop' && !(scale > 0)) return { ok: false, message: 'Enter the maximum CGPA of your scale, for example 4 or 10.' };
    if (method === 'custom' && !(mult > 0)) return { ok: false, message: 'Enter a multiplier greater than 0.' };

    var maxCgpa = method === '95' ? 10 : (method === 'prop' ? scale : Infinity);
    var value, formula, warning = '';
    if (dir === 'toPct') {
      if (val > maxCgpa) return { ok: false, message: 'CGPA cannot be higher than ' + fmt(maxCgpa) + ' on this scale.' };
      if (method === '95') { value = val * 9.5; formula = fmt(val) + ' \u00d7 9.5'; }
      else if (method === 'prop') { value = val / scale * 100; formula = fmt(val) + ' \u00f7 ' + fmt(scale) + ' \u00d7 100'; }
      else { value = val * mult; formula = fmt(val) + ' \u00d7 ' + fmt(mult); }
      if (value > 100) warning = 'This is above 100% \u2014 check that your multiplier matches your scale.';
      return { ok: true, value: round2(value), unit: '%', formula: formula + ' = ' + fmt(value) + '%', warning: warning };
    }
    if (val > 100) return { ok: false, message: 'Percentage cannot be higher than 100.' };
    if (method === '95') { value = val / 9.5; formula = fmt(val) + ' \u00f7 9.5'; }
    else if (method === 'prop') { value = val / 100 * scale; formula = fmt(val) + ' \u00f7 100 \u00d7 ' + fmt(scale); }
    else { value = val / mult; formula = fmt(val) + ' \u00f7 ' + fmt(mult); }
    return { ok: true, value: round2(value), unit: '', formula: formula + ' = ' + fmt(value), warning: '' };
  }

  var dir = document.getElementById('dir'), method = document.getElementById('method');
  var scale = document.getElementById('scale'), mult = document.getElementById('mult'), val = document.getElementById('val');
  var scaleWrap = document.getElementById('scale-wrap'), multWrap = document.getElementById('mult-wrap');
  var big = document.getElementById('res-big'), sub = document.getElementById('res-sub');
  var resLabel = document.getElementById('res-label'), valLabel = document.getElementById('val-label');

  function render(){
    scaleWrap.style.display = method.value === 'prop' ? 'block' : 'none';
    multWrap.style.display = method.value === 'custom' ? 'block' : 'none';
    var toPct = dir.value === 'toPct';
    valLabel.textContent = toPct ? 'CGPA' : 'Percentage (%)';
    resLabel.textContent = toPct ? 'Percentage' : 'CGPA';
    var r = convert(dir.value, method.value, parseFloat(val.value), parseFloat(scale.value), parseFloat(mult.value));
    if (!r.ok) { big.textContent = '\u2014'; sub.textContent = r.message; return; }
    big.textContent = r.value + r.unit;
    sub.textContent = r.formula + (r.warning ? ' \u2014 ' + r.warning : '');
  }
  [dir, method, scale, mult, val].forEach(function(e){ e.addEventListener('input', render); e.addEventListener('change', render); });
  render();
})();
</script>
"""
    emit("student-tools", "cgpa-to-percentage-calculator.html",
         "CGPA to Percentage Calculator \u2014 Convert Both Ways | Toolpeg",
         "Convert CGPA to percentage and percentage to CGPA using the 9.5 multiplier, a proportional formula or your own multiplier. Free online calculator.",
         "student", body, script)


# =====================================================================
# 3. PERCENTAGE -> GPA
# =====================================================================
GPA_TABLE = [  # (min percent, letter, gpa)
    (93, "A", 4.0), (90, "A-", 3.7), (87, "B+", 3.3), (83, "B", 3.0), (80, "B-", 2.7),
    (77, "C+", 2.3), (73, "C", 2.0), (70, "C-", 1.7), (67, "D+", 1.3), (63, "D", 1.0),
    (60, "D-", 0.7), (0, "F", 0.0),
]


def gen_percentage_gpa():
    rows = []
    for i, (mn, letter, gpa) in enumerate(GPA_TABLE):
        top = 100 if i == 0 else GPA_TABLE[i - 1][0] - 1
        rng = f"Below {GPA_TABLE[i - 1][0]}" if mn == 0 else f"{mn}&ndash;{top}"
        rows.append(f"<tr><td>{rng}</td><td>{letter}</td><td>{gpa:.1f}</td></tr>")
    table_html = "\n            ".join(rows)
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('Student Tools', 'Percentage to GPA Calculator')}
    <div class="tool-head">
      {head('Grades', 'Percentage to GPA Calculator', 'Convert a percentage to a letter grade and a 4.0 GPA using the common US scale.')}
    </div>
    <div class="grid-2">
      <div class="panel">
        <div class="field">
          <label for="pct">Percentage (%)</label>
          <input type="number" id="pct" value="85" min="0" max="100" step="0.01">
        </div>
        <div class="field">
          <label for="method">Method</label>
          <select id="method">
            <option value="table">US letter-grade table (common)</option>
            <option value="linear">Linear: percentage &divide; 100 &times; 4</option>
          </select>
        </div>
        <p class="note">Schools set their own cutoffs. Check your school&rsquo;s grading policy before using this number on an application.</p>
      </div>
      <div class="panel">
        <div class="result-box" aria-live="polite">
          <span class="label">GPA (4.0 scale)</span>
          <div class="big" id="gpa-out">&mdash;</div>
          <div class="sub" id="gpa-sub"></div>
        </div>
      </div>
    </div>
    <div class="panel" style="margin-top:20px">
      <h2 class="panel-title">The table used by the letter-grade method</h2>
      <div class="table-wrap">
        <table class="data-table">
          <thead><tr><th scope="col">Percentage</th><th scope="col">Letter</th><th scope="col">GPA</th></tr></thead>
          <tbody>
            {table_html}
          </tbody>
        </table>
      </div>
    </div>
  </div>
</main>
"""
    script = r"""<script>
(function(){
  var TABLE = __TABLE__;

  function pctToGpa(p, method){
    if (!isFinite(p) || p < 0 || p > 100) return null;
    if (method === 'linear') return { gpa: Math.round(p / 100 * 4 * 100) / 100, letter: null };
    for (var i = 0; i < TABLE.length; i++) {
      if (p >= TABLE[i][0]) return { gpa: TABLE[i][2], letter: TABLE[i][1] };
    }
    return null;
  }

  var pct = document.getElementById('pct'), method = document.getElementById('method');
  var out = document.getElementById('gpa-out'), sub = document.getElementById('gpa-sub');
  function render(){
    var p = parseFloat(pct.value);
    var r = pctToGpa(p, method.value);
    if (!r) { out.textContent = '\u2014'; sub.textContent = isFinite(p) ? 'Enter a percentage between 0 and 100.' : ''; return; }
    out.textContent = method.value === 'linear' ? r.gpa.toFixed(2) : r.gpa.toFixed(1);
    sub.textContent = r.letter ? ('Letter grade ' + r.letter + ' (' + p + '%)') : ('Linear estimate for ' + p + '%');
  }
  pct.addEventListener('input', render);
  method.addEventListener('change', render);
  render();
})();
</script>
""".replace("__TABLE__", json.dumps([[a, b, c] for a, b, c in GPA_TABLE]))
    emit("student-tools", "percentage-to-gpa-calculator.html",
         "Percentage to GPA Calculator \u2014 4.0 Scale Converter | Toolpeg",
         "Convert a percentage to a letter grade and a 4.0 GPA using the common US table or a simple linear method. Free online calculator.",
         "student", body, script)


# =====================================================================
# 4. AGGREGATE CALCULATOR
# =====================================================================
def gen_aggregate():
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('Student Tools', 'Aggregate Calculator')}
    <div class="tool-head">
      {head('Grades', 'Aggregate Calculator', 'Combine weighted marks &mdash; matric, intermediate, entry test &mdash; into a single merit aggregate.')}
    </div>
    <div class="grid-2">
      <div>
        <div class="panel">
          <p class="note" style="margin-top:0;margin-bottom:14px"><strong>The rows below are an example only.</strong> Replace the marks and weights with the formula your university publishes for this year.</p>
          <div id="rows"></div>
          <button type="button" class="btn btn-outline" id="add-row" style="margin-top:6px">+ Add component</button>
        </div>
      </div>
      <div>
        <div class="panel">
          <div class="result-box" aria-live="polite">
            <span class="label">Aggregate</span>
            <div class="big" id="agg-out">&mdash;</div>
            <div class="sub" id="agg-sub"></div>
          </div>
          <div class="table-wrap">
            <table class="data-table">
              <thead><tr><th scope="col">Component</th><th scope="col">Marks %</th><th scope="col">Weight</th><th scope="col">Adds</th></tr></thead>
              <tbody id="parts"></tbody>
            </table>
          </div>
        </div>
      </div>
    </div>
  </div>
</main>
"""
    script = r"""<script>
(function(){
  function calcAggregate(rows){
    var sum = 0, totalWeight = 0, parts = [], invalid = null;
    rows.forEach(function(r, i){
      var w = r.weight > 0 ? r.weight : 0;
      if (!(r.total > 0)) { parts.push(null); return; }
      if (!(r.obtained >= 0) || r.obtained > r.total) {
        invalid = invalid || ('Row ' + (i + 1) + ': obtained marks must be between 0 and the total marks.');
        parts.push(null); return;
      }
      var pct = r.obtained / r.total * 100;
      parts.push({ pct: pct, weight: w, name: r.name });
      sum += pct * w; totalWeight += w;
    });
    if (invalid) return { error: invalid };
    if (!(totalWeight > 0)) return { aggregate: null, totalWeight: 0, parts: parts };
    parts.forEach(function(p){ if (p) p.contribution = p.pct * p.weight / totalWeight; });
    return { aggregate: sum / totalWeight, totalWeight: totalWeight, parts: parts };
  }

  var rowsEl = document.getElementById('rows');
  var out = document.getElementById('agg-out'), sub = document.getElementById('agg-sub'), partsEl = document.getElementById('parts');

  function addRow(name, obtained, total, weight){
    var row = document.createElement('div');
    row.className = 'row';
    row.style.marginBottom = '12px';
    row.innerHTML =
      '<div class="field" style="margin-bottom:0;flex:2;min-width:150px"><label>Component</label><input type="text" class="c-name" value="' + (name || '') + '" placeholder="e.g. Entry test"></div>' +
      '<div class="field" style="margin-bottom:0;min-width:90px"><label>Obtained</label><input type="number" class="c-obt" min="0" step="any" value="' + (obtained === undefined ? '' : obtained) + '"></div>' +
      '<div class="field" style="margin-bottom:0;min-width:90px"><label>Total</label><input type="number" class="c-tot" min="0" step="any" value="' + (total === undefined ? '' : total) + '"></div>' +
      '<div class="field" style="margin-bottom:0;min-width:90px"><label>Weight %</label><input type="number" class="c-w" min="0" max="100" step="any" value="' + (weight === undefined ? '' : weight) + '"></div>' +
      '<button type="button" class="btn btn-outline remove-row" aria-label="Remove this component" style="flex:0 0 auto;padding:11px 14px;align-self:flex-end">&times;</button>';
    rowsEl.appendChild(row);
    row.querySelector('.remove-row').addEventListener('click', function(){ row.remove(); render(); });
    row.querySelectorAll('input').forEach(function(i){ i.addEventListener('input', render); });
  }

  function readRows(){
    return Array.prototype.map.call(rowsEl.querySelectorAll('.row'), function(row){
      return {
        name: row.querySelector('.c-name').value.trim() || 'Component',
        obtained: parseFloat(row.querySelector('.c-obt').value),
        total: parseFloat(row.querySelector('.c-tot').value),
        weight: parseFloat(row.querySelector('.c-w').value)
      };
    });
  }

  function render(){
    var r = calcAggregate(readRows());
    partsEl.innerHTML = '';
    if (r.error) { out.textContent = '\u2014'; sub.textContent = r.error; return; }
    if (r.aggregate === null) { out.textContent = '\u2014'; sub.textContent = 'Enter marks, totals and weights to see your aggregate.'; return; }
    out.textContent = (Math.round(r.aggregate * 100) / 100) + '%';
    sub.textContent = r.totalWeight === 100 ? 'Weights add up to 100%.' : ('Weights add up to ' + (Math.round(r.totalWeight * 100) / 100) + '%, so the result is scaled to a percentage of that total.');
    r.parts.forEach(function(p){
      if (!p) return;
      var tr = document.createElement('tr');
      [p.name, (Math.round(p.pct * 100) / 100) + '%', p.weight + '%', (Math.round(p.contribution * 100) / 100)].forEach(function(t){
        var td = document.createElement('td'); td.textContent = t; tr.appendChild(td);
      });
      partsEl.appendChild(tr);
    });
  }

  document.getElementById('add-row').addEventListener('click', function(){ addRow(); });
  addRow('Matric', 900, 1100, 10);
  addRow('Intermediate', 850, 1100, 40);
  addRow('Entry test', 150, 200, 50);
  render();
})();
</script>
"""
    emit("student-tools", "aggregate-calculator.html",
         "Aggregate Calculator \u2014 Merit Formula with Custom Weights | Toolpeg",
         "Calculate your merit aggregate from weighted marks such as matric, intermediate and entry test. Set your own weights. Free online calculator.",
         "student", body, script)


# =====================================================================
# 5/6. PDF: ROTATE + DELETE PAGES (shared page-range parser)
# =====================================================================
PAGE_SPEC_JS = r"""
  // Parses "1, 3-5" into sorted, unique zero-based page indexes. Throws a readable Error.
  function parsePageSpec(spec, max){
    var s = String(spec).replace(/\s*-\s*/g, '-').trim();
    if (!s) return [];
    var set = new Set();
    s.split(/[\s,]+/).forEach(function(part){
      if (!part) return;
      var m = part.match(/^(\d+)(?:-(\d+))?$/);
      if (!m) throw new Error('Could not read "' + part + '". Use page numbers and ranges like 1, 3-5.');
      var a = parseInt(m[1], 10), b = m[2] ? parseInt(m[2], 10) : a;
      if (a > b) throw new Error('The range "' + part + '" goes backwards. Write it as ' + b + '-' + a + '.');
      if (a < 1 || b > max) throw new Error('Page ' + (a < 1 ? a : b) + ' is outside this PDF (it has ' + max + ' page' + (max === 1 ? '' : 's') + ').');
      for (var i = a; i <= b; i++) set.add(i - 1);
    });
    return Array.from(set).sort(function(x, y){ return x - y; });
  }

  function friendlyPdfError(e){
    var m = (e && e.message) || '';
    if (/encrypt/i.test(m)) return 'This PDF is password-protected. Remove the password and try again.';
    return 'Could not read that PDF: ' + m;
  }
"""


def _pdf_page(kind):
    if kind == "rotate":
        opts = """<div class="field">
          <label for="angle">Rotate by</label>
          <select id="angle"><option value="90">90&deg; clockwise</option><option value="180">180&deg;</option><option value="270">90&deg; counter-clockwise</option></select>
        </div>
        <div class="field">
          <label for="pages">Pages to rotate (optional)</label>
          <input type="text" id="pages" placeholder="e.g. 1, 3-5" autocomplete="off">
          <span class="hint">Leave blank to rotate every page.</span>
        </div>"""
        btn = "Rotate &amp; download"
        note = "Only the page orientation changes &mdash; text and images are not re-rendered, so quality is unchanged."
        crumb_t, h1, desc = "Rotate PDF", "Rotate PDF", "Rotate every page of a PDF, or just the pages you choose, and download the corrected file."
    else:
        opts = """<div class="field">
          <label for="pages">Pages to delete</label>
          <input type="text" id="pages" placeholder="e.g. 2, 5-7" autocomplete="off">
          <span class="hint">Use commas and dashes. At least one page must remain.</span>
        </div>"""
        btn = "Delete pages &amp; download"
        note = "The remaining pages keep their original order. Your file is processed in your browser and never uploaded."
        crumb_t, h1, desc = "Delete PDF Pages", "Delete PDF Pages", "Remove blank, duplicate or unwanted pages from a PDF and download the rest."
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('PDF Tools', crumb_t)}
    <div class="tool-head">
      {head('Edit', h1, desc)}
    </div>
    <div class="dropzone" id="dz" tabindex="0" role="button" aria-label="Upload PDF">
      {DZ_SVG}
      <h3>Drop a PDF here, or click to browse</h3>
      <p>PDF &middot; processed on your device</p>
    </div>
    <input type="file" id="file-input" accept="application/pdf,.pdf" hidden>
    <div id="error" class="error-box" role="alert"></div>
    <div id="options-wrap" class="grid-2" style="display:none;margin-top:18px">
      <div class="panel">
        <div class="field"><label>Loaded PDF</label><div id="file-info" style="font-size:13px;color:var(--text-muted)"></div></div>
        {opts}
      </div>
      <div class="panel">
        <button type="button" class="btn btn-primary btn-block" id="go-btn">{btn}</button>
        <div class="result-box" id="result" style="display:none;margin-top:14px" aria-live="polite">
          <span class="label">Done</span>
          <div class="sub" id="result-text" style="margin-top:4px"></div>
        </div>
        <p class="note">{note}</p>
      </div>
    </div>
  </div>
</main>
"""
    return body


PDF_COMMON_TOP = r"""
  var dz = document.getElementById('dz'), input = document.getElementById('file-input'), err = document.getElementById('error');
  var opts = document.getElementById('options-wrap'), info = document.getElementById('file-info');
  var goBtn = document.getElementById('go-btn'), result = document.getElementById('result'), resultText = document.getElementById('result-text');
  var file = null, total = 0;

  setupDropzone(dz, input, async function(files){
    hideError(err);
    var f = files[0];
    if (f.type !== 'application/pdf' && !/\.pdf$/i.test(f.name)) { showError(err, 'Please choose a PDF file.'); return; }
    if (!window.PDFLib) { showError(err, "Couldn't load the PDF engine. Check your connection and try again."); return; }
    try {
      var doc = await PDFLib.PDFDocument.load(await f.arrayBuffer());
      total = doc.getPageCount(); file = f;
      info.textContent = f.name + '  \u00b7  ' + total + ' page' + (total === 1 ? '' : 's');
      opts.style.display = 'grid'; result.style.display = 'none';
    } catch (e) { showError(err, friendlyPdfError(e)); }
  });
"""


def gen_rotate_pdf():
    script = PDFLIB + "\n" + FU + "\n<script>\n(function(){\n" + PAGE_SPEC_JS + PDF_COMMON_TOP + r"""
  goBtn.addEventListener('click', async function(){
    if (!file) return;
    hideError(err);
    var idxs;
    try { idxs = parsePageSpec(document.getElementById('pages').value, total); }
    catch (e) { showError(err, e.message); return; }
    if (!idxs.length) idxs = Array.from({ length: total }, function(_, i){ return i; });
    var delta = parseInt(document.getElementById('angle').value, 10);
    goBtn.disabled = true;
    try {
      var doc = await PDFLib.PDFDocument.load(await file.arrayBuffer());
      var pages = doc.getPages();
      idxs.forEach(function(i){
        var cur = pages[i].getRotation().angle;
        pages[i].setRotation(PDFLib.degrees((((cur + delta) % 360) + 360) % 360));
      });
      var bytes = await doc.save();
      downloadBlob(new Blob([bytes], { type: 'application/pdf' }), stripExt(file.name) + '-rotated.pdf');
      resultText.textContent = 'Rotated ' + idxs.length + ' of ' + total + ' page' + (total === 1 ? '' : 's') + '.';
      result.style.display = 'block';
    } catch (e) { showError(err, 'Could not rotate that PDF: ' + e.message); }
    finally { goBtn.disabled = false; }
  });
})();
</script>
"""
    emit("pdf-tools", "rotate-pdf.html",
         "Rotate PDF Online \u2014 Rotate Pages Free, No Upload | Toolpeg",
         "Rotate all or selected pages of a PDF by 90, 180 or 270 degrees and download the result. Free, private, runs in your browser.",
         "pdf", _pdf_page("rotate"), script)


def gen_delete_pdf_pages():
    script = PDFLIB + "\n" + FU + "\n<script>\n(function(){\n" + PAGE_SPEC_JS + PDF_COMMON_TOP + r"""
  goBtn.addEventListener('click', async function(){
    if (!file) return;
    hideError(err);
    var idxs;
    try { idxs = parsePageSpec(document.getElementById('pages').value, total); }
    catch (e) { showError(err, e.message); return; }
    if (!idxs.length) { showError(err, 'Enter the pages you want to delete, for example 2, 5-7.'); return; }
    if (idxs.length >= total) { showError(err, 'That would delete every page. At least one page must remain.'); return; }
    goBtn.disabled = true;
    try {
      var doc = await PDFLib.PDFDocument.load(await file.arrayBuffer());
      for (var i = idxs.length - 1; i >= 0; i--) doc.removePage(idxs[i]);
      var bytes = await doc.save();
      downloadBlob(new Blob([bytes], { type: 'application/pdf' }), stripExt(file.name) + '-edited.pdf');
      var left = total - idxs.length;
      resultText.textContent = 'Removed ' + idxs.length + ' page' + (idxs.length === 1 ? '' : 's') + '. ' + left + ' page' + (left === 1 ? '' : 's') + ' left.';
      result.style.display = 'block';
    } catch (e) { showError(err, 'Could not edit that PDF: ' + e.message); }
    finally { goBtn.disabled = false; }
  });
})();
</script>
"""
    emit("pdf-tools", "delete-pdf-pages.html",
         "Delete PDF Pages Online \u2014 Remove Pages Free | Toolpeg",
         "Remove unwanted pages from a PDF by entering page numbers or ranges, then download the rest. Free, private, runs in your browser.",
         "pdf", _pdf_page("delete"), script)


# =====================================================================
# 7. ROTATE & FLIP IMAGE
# =====================================================================
def gen_rotate_image():
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('Image Tools', 'Rotate &amp; Flip Image')}
    <div class="tool-head">
      {head('Edit', 'Rotate &amp; Flip Image', 'Rotate in 90&deg; steps, flip horizontally or vertically, preview the result and download it.')}
    </div>
    <div class="grid-2">
      <div>
        <div class="dropzone" id="dz" tabindex="0" role="button" aria-label="Upload image">
          {DZ_SVG}
          <h3>Drop an image here, or click to browse</h3>
          <p>JPG / PNG / WEBP &middot; processed on your device</p>
        </div>
        <input type="file" id="file-input" accept="image/jpeg,image/png,image/webp" hidden>
        <div id="error" class="error-box" role="alert"></div>
        <div id="stage" style="margin-top:18px"></div>
        <p class="dims" id="dims" aria-live="polite"></p>
      </div>
      <div>
        <div class="panel">
          <div class="field"><label>Selected file</label><div id="file-info" style="font-size:13px;color:var(--text-muted)">No file yet</div></div>
          <div class="row" style="margin-bottom:12px">
            <button type="button" class="btn btn-outline" data-op="ccw" disabled>&#8630; Rotate left</button>
            <button type="button" class="btn btn-outline" data-op="cw" disabled>Rotate right &#8631;</button>
          </div>
          <div class="row" style="margin-bottom:12px">
            <button type="button" class="btn btn-outline" data-op="180" disabled>Rotate 180&deg;</button>
            <button type="button" class="btn btn-outline" id="reset-btn" disabled>Reset</button>
          </div>
          <div class="row" style="margin-bottom:18px">
            <button type="button" class="btn btn-outline" data-op="fh" disabled>Flip horizontal</button>
            <button type="button" class="btn btn-outline" data-op="fv" disabled>Flip vertical</button>
          </div>
          <button type="button" class="btn btn-primary btn-block" id="download-btn" disabled>Download image</button>
          <p class="note">JPG files are saved as JPG; PNG and WebP files are saved as PNG so transparency is preserved. Nothing is uploaded.</p>
        </div>
      </div>
    </div>
  </div>
</main>
"""
    script = FU + "\n" + r"""<script>
(function(){
  // Bakes one operation into a new canvas. Pure function of (canvas, op).
  function transform(src, op){
    var w = src.width, h = src.height;
    var swap = (op === 'cw' || op === 'ccw');
    var out = document.createElement('canvas');
    out.width = swap ? h : w;
    out.height = swap ? w : h;
    var ctx = out.getContext('2d');
    if (op === 'cw') { ctx.translate(h, 0); ctx.rotate(Math.PI / 2); }
    else if (op === 'ccw') { ctx.translate(0, w); ctx.rotate(-Math.PI / 2); }
    else if (op === '180') { ctx.translate(w, h); ctx.rotate(Math.PI); }
    else if (op === 'fh') { ctx.translate(w, 0); ctx.scale(-1, 1); }
    else if (op === 'fv') { ctx.translate(0, h); ctx.scale(1, -1); }
    ctx.drawImage(src, 0, 0);
    return out;
  }

  var dz = document.getElementById('dz'), input = document.getElementById('file-input'), err = document.getElementById('error');
  var stage = document.getElementById('stage'), dims = document.getElementById('dims'), info = document.getElementById('file-info');
  var controls = document.querySelectorAll('[data-op], #reset-btn, #download-btn');
  var original = null, work = null, file = null;

  function fromImage(img){
    var c = document.createElement('canvas');
    c.width = img.naturalWidth; c.height = img.naturalHeight;
    c.getContext('2d').drawImage(img, 0, 0);
    return c;
  }
  function show(){
    stage.innerHTML = '';
    work.className = 'canvas-preview';
    stage.appendChild(work);
    dims.textContent = work.width + ' \u00d7 ' + work.height + ' px';
  }

  setupDropzone(dz, input, async function(files){
    hideError(err);
    var f = files[0];
    if (!f.type.startsWith('image/')) { showError(err, 'Please choose an image file.'); return; }
    try {
      var loaded = await loadImage(f);
      original = loaded.img; file = f;
      work = fromImage(original);
      info.textContent = f.name + '  \u00b7  ' + humanFileSize(f.size);
      controls.forEach(function(b){ b.disabled = false; });
      show();
    } catch (e) { showError(err, e.message); }
  });

  document.querySelectorAll('[data-op]').forEach(function(btn){
    btn.addEventListener('click', function(){ if (!work) return; work = transform(work, btn.getAttribute('data-op')); show(); });
  });
  document.getElementById('reset-btn').addEventListener('click', function(){ if (!original) return; work = fromImage(original); show(); });

  document.getElementById('download-btn').addEventListener('click', async function(){
    if (!work || !file) return;
    try {
      var isJpg = file.type === 'image/jpeg';
      var blob = await canvasToBlob(work, isJpg ? 'image/jpeg' : 'image/png', isJpg ? 0.92 : undefined);
      downloadBlob(blob, stripExt(file.name) + '-edited.' + (isJpg ? 'jpg' : 'png'));
    } catch (e) { showError(err, 'Could not save the image: ' + e.message); }
  });
})();
</script>
"""
    emit("image-tools", "rotate-image.html",
         "Rotate &amp; Flip Image Online \u2014 Free, No Upload | Toolpeg",
         "Rotate an image by 90 or 180 degrees, or flip it horizontally or vertically, then download it. Free, private, runs in your browser.",
         "image", body, script)


# =====================================================================
# 8. IMAGE <-> BASE64
# =====================================================================
def gen_image_base64():
    body = f"""<main class="tool-shell">
  <div class="wrap">
    {crumb('Image Tools', 'Image to Base64 Converter')}
    <div class="tool-head">
      {head('Convert', 'Image to Base64 Converter', 'Encode an image as a Base64 data URL, or paste Base64 to turn it back into an image.')}
    </div>
    <div class="grid-2">
      <div class="panel">
        <h2 class="panel-title">Image to Base64</h2>
        <div class="dropzone" id="dz" tabindex="0" role="button" aria-label="Upload image" style="padding:28px 16px">
          {DZ_SVG}
          <h3>Drop an image here, or click to browse</h3>
          <p>Up to 5 MB &middot; processed on your device</p>
        </div>
        <input type="file" id="file-input" accept="image/*" hidden>
        <div id="error" class="error-box" role="alert"></div>
        <div class="field" style="margin-top:16px">
          <label for="fmt">Output format</label>
          <select id="fmt">
            <option value="dataurl">Data URL</option>
            <option value="base64">Base64 only</option>
            <option value="img">HTML &lt;img&gt; tag</option>
            <option value="css">CSS background</option>
          </select>
        </div>
        <div class="field">
          <label for="enc-out">Result</label>
          <textarea id="enc-out" class="code-area" readonly placeholder="Your encoded image appears here"></textarea>
          <span class="hint" id="enc-info"></span>
        </div>
        <div class="btn-row"><button type="button" class="btn btn-primary" id="copy-btn" disabled>Copy</button><span id="copy-msg" class="note" style="margin:0;align-self:center" aria-live="polite"></span></div>
      </div>
      <div class="panel">
        <h2 class="panel-title">Base64 to image</h2>
        <div class="field">
          <label for="dec-in">Paste Base64 or a data URL</label>
          <textarea id="dec-in" class="code-area" placeholder="data:image/png;base64,iVBORw0KGgo&hellip;"></textarea>
        </div>
        <div id="dec-error" class="error-box" role="alert"></div>
        <div id="dec-stage" style="margin:14px 0"></div>
        <button type="button" class="btn btn-outline" id="dec-download" disabled>Download image</button>
        <p class="note">Base64 text is about a third larger than the original file, so it works best for small icons rather than large photos.</p>
      </div>
    </div>
  </div>
</main>
"""
    script = FU + "\n" + r"""<script>
(function(){
  var MAX_BYTES = 5 * 1024 * 1024;
  var EXT = { 'image/png': 'png', 'image/jpeg': 'jpg', 'image/gif': 'gif', 'image/webp': 'webp', 'image/svg+xml': 'svg' };

  // Accepts a data URL or a raw Base64 string; returns {mime, base64, dataUrl} or throws.
  function normalizeBase64Input(str){
    var s = String(str).trim();
    if (!s) throw new Error('Paste some Base64 first.');
    var mime = null, b64;
    var m = s.match(/^data:(image\/[a-zA-Z0-9.+-]+);base64,([\s\S]*)$/i);
    if (m) { mime = m[1].toLowerCase(); b64 = m[2]; }
    else if (/^data:/i.test(s)) throw new Error('That data URL is not a Base64-encoded image.');
    else b64 = s;
    b64 = b64.replace(/\s+/g, '');
    if (!/^[A-Za-z0-9+\/]*={0,2}$/.test(b64)) throw new Error('That does not look like valid Base64.');
    while (b64.length % 4) b64 += '=';
    if (!mime) {
      var head;
      try { head = atob(b64.slice(0, 24)); } catch (e) { throw new Error('That does not look like valid Base64.'); }
      var bytes = []; for (var i = 0; i < head.length; i++) bytes.push(head.charCodeAt(i));
      var ascii = head;
      if (bytes[0] === 0x89 && ascii.indexOf('PNG') === 1) mime = 'image/png';
      else if (bytes[0] === 0xFF && bytes[1] === 0xD8) mime = 'image/jpeg';
      else if (ascii.indexOf('GIF8') === 0) mime = 'image/gif';
      else if (ascii.indexOf('RIFF') === 0 && ascii.indexOf('WEBP') === 8) mime = 'image/webp';
      else if (/^\s*(<svg|<\?xml)/i.test(ascii)) mime = 'image/svg+xml';
      else throw new Error('Could not recognise an image in that Base64. Try pasting the full data URL.');
    }
    return { mime: mime, base64: b64, dataUrl: 'data:' + mime + ';base64,' + b64 };
  }

  function formatOutput(kind, dataUrl){
    if (kind === 'base64') return dataUrl.split(',')[1];
    if (kind === 'img') return '<img src="' + dataUrl + '" alt="">';
    if (kind === 'css') return 'background-image: url("' + dataUrl + '");';
    return dataUrl;
  }

  // ---- encode side ----
  var dz = document.getElementById('dz'), input = document.getElementById('file-input'), err = document.getElementById('error');
  var fmt = document.getElementById('fmt'), encOut = document.getElementById('enc-out'), encInfo = document.getElementById('enc-info');
  var copyBtn = document.getElementById('copy-btn'), copyMsg = document.getElementById('copy-msg');
  var dataUrl = '', origSize = 0;

  function renderEncode(){
    if (!dataUrl) return;
    encOut.value = formatOutput(fmt.value, dataUrl);
    var len = dataUrl.split(',')[1].length;
    var over = Math.round((len / origSize - 1) * 100);
    encInfo.textContent = 'Original ' + humanFileSize(origSize) + ' \u00b7 Base64 ' + len.toLocaleString() + ' characters (about ' + over + '% larger).';
  }

  setupDropzone(dz, input, function(files){
    hideError(err); copyMsg.textContent = '';
    var f = files[0];
    if (!f.type.startsWith('image/')) { showError(err, 'Please choose an image file.'); return; }
    if (f.size > MAX_BYTES) { showError(err, 'That image is over 5 MB. Base64 is best for small images \u2014 try compressing it first.'); return; }
    var reader = new FileReader();
    reader.onload = function(){ dataUrl = reader.result; origSize = f.size; copyBtn.disabled = false; renderEncode(); };
    reader.onerror = function(){ showError(err, 'Could not read that file.'); };
    reader.readAsDataURL(f);
  });
  fmt.addEventListener('change', renderEncode);
  copyBtn.addEventListener('click', async function(){
    var ok = await copyText(encOut.value);
    copyMsg.textContent = ok ? 'Copied.' : 'Copy failed \u2014 select the text and copy it manually.';
  });

  // ---- decode side ----
  var decIn = document.getElementById('dec-in'), decErr = document.getElementById('dec-error');
  var decStage = document.getElementById('dec-stage'), decBtn = document.getElementById('dec-download');
  var decoded = null;

  function renderDecode(){
    hideError(decErr); decStage.innerHTML = ''; decBtn.disabled = true; decoded = null;
    if (!decIn.value.trim()) return;
    try {
      decoded = normalizeBase64Input(decIn.value);
      var img = new Image();
      img.className = 'canvas-preview';
      img.alt = 'Decoded image preview';
      img.onerror = function(){ showError(decErr, 'That Base64 could not be displayed as an image.'); decBtn.disabled = true; decoded = null; decStage.innerHTML = ''; };
      img.onload = function(){ decBtn.disabled = false; };
      img.src = decoded.dataUrl;
      decStage.appendChild(img);
    } catch (e) { showError(decErr, e.message); }
  }
  decIn.addEventListener('input', renderDecode);
  decBtn.addEventListener('click', function(){
    if (!decoded) return;
    var bin = atob(decoded.base64), arr = new Uint8Array(bin.length);
    for (var i = 0; i < bin.length; i++) arr[i] = bin.charCodeAt(i);
    downloadBlob(new Blob([arr], { type: decoded.mime }), 'decoded-image.' + (EXT[decoded.mime] || 'png'));
  });
})();
</script>
"""
    emit("image-tools", "image-to-base64.html",
         "Image to Base64 Converter \u2014 Encode and Decode Online | Toolpeg",
         "Convert an image to a Base64 data URL, &lt;img&gt; tag or CSS rule, or decode Base64 back to an image. Free, private, runs in your browser.",
         "image", body, script)


if __name__ == "__main__":
    gen_word_counter()
    gen_cgpa_percentage()
    gen_percentage_gpa()
    gen_aggregate()
    gen_rotate_pdf()
    gen_delete_pdf_pages()
    gen_rotate_image()
    gen_image_base64()
