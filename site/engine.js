/* Polyglotarium — browser engine.
 *
 * A JavaScript port of the Python transfer layer, reading the same pack data.
 * It covers the patterns the pack declares: SOV order, postpositions, ergative
 * perfectives, the four special clause frames, tense and aspect, negation,
 * questions, modals, agreement in person/gender/number/honour, idioms,
 * phrases and names.
 *
 * Nothing here is a second implementation of the *data*: the lexicon,
 * paradigms, idioms and names all come from packs/hi/*.json at build time.
 */

(function (root) {
  'use strict';

  // ---------------------------------------------------------------- script
  const VIRAMA = '\u094d', NUKTA = '\u093c';

  const CONS = {
    'क':'k','ख':'kh','ग':'g','घ':'gh','ङ':'ṅ','च':'c','छ':'ch','ज':'j','झ':'jh','ञ':'ñ',
    'ट':'ṭ','ठ':'ṭh','ड':'ḍ','ढ':'ḍh','ण':'ṇ','त':'t','थ':'th','द':'d','ध':'dh','न':'n',
    'प':'p','फ':'ph','ब':'b','भ':'bh','म':'m','य':'y','र':'r','ल':'l','व':'v',
    'श':'ś','ष':'ṣ','स':'s','ह':'h','क़':'q','ख़':'ḵẖ','ग़':'ġ','ज़':'z','ड़':'ṛ','ढ़':'ṛh','फ़':'f','य़':'ẏ'
  };
  const VOW = {
    'अ':'a','आ':'ā','इ':'i','ई':'ī','उ':'u','ऊ':'ū','ऋ':'r̥','ॠ':'r̥̄','ऌ':'ḷ',
    'ए':'e','ऐ':'ai','ओ':'o','औ':'au','ऍ':'ĕ','ऑ':'ŏ'
  };
  const MAT = {
    'ा':'ā','ि':'i','ी':'ī','ु':'u','ू':'ū','ृ':'r̥','ॄ':'r̥̄','ॢ':'ḷ',
    'े':'e','ै':'ai','ो':'o','ौ':'au','ॅ':'ĕ','ॉ':'ŏ'
  };
  const SIGNS = { '\u0902':'ṃ', '\u0901':'m̐', '\u0903':'ḥ' };

  function toIast(text, dropFinalSchwa) {
    if (dropFinalSchwa === undefined) dropFinalSchwa = true;
    const n = text.length;
    let out = '';
    let i = 0;
    while (i < n) {
      const ch = text[i];
      let nxt = i + 1 < n ? text[i + 1] : '';
      if (CONS[ch] !== undefined) {
        let rom = CONS[ch];
        if (nxt === NUKTA) { rom = CONS[ch + NUKTA] || rom; i += 1; nxt = i + 1 < n ? text[i + 1] : ''; }
        if (nxt === VIRAMA) { out += rom; i += 2; continue; }
        if (MAT[nxt] !== undefined) { out += rom + MAT[nxt]; i += 2; continue; }
        const atWordEnd = (i + 1 === n) || !/[A-Za-z\u0900-\u097F]/.test(nxt);
        const conjunct = i > 0 && text[i - 1] === VIRAMA;
        out += (dropFinalSchwa && atWordEnd && !conjunct) ? rom : rom + 'a';
        i += 1;
        continue;
      }
      if (VOW[ch] !== undefined) { out += VOW[ch]; i += 1; continue; }
      if (SIGNS[ch] !== undefined) { out += SIGNS[ch]; i += 1; continue; }
      if (ch === VIRAMA) { i += 1; continue; }
      out += ch;
      i += 1;
    }
    return out;
  }

  const EN_DIGRAPHS = [
    ['tion','शन',null],['sion','शन',null],['ture','चर',null],['sch','स',null],
    ['tch','च',null],['dge','ज',null],['sh','श',null],['ch','च',null],['th','थ',null],
    ['ph','फ़',null],['wh','व',null],['ck','क',null],['kn','न',null],['wr','र',null],
    ['ee','','ई'],['ea','','ई'],['oo','','ऊ'],['ou','','औ'],['ow','','ओ'],
    ['oa','','ओ'],['ai','','ए'],['ay','','ए']
  ];
  const EN_SINGLE = {
    b:'ब',c:'क',d:'ड',f:'फ़',g:'ग',h:'ह',j:'ज',k:'क',l:'ल',m:'म',n:'न',p:'प',
    q:'क',r:'र',s:'स',t:'ट',v:'व',w:'व',x:'क्स',y:'य',z:'ज़'
  };
  const EN_VOWELS = { a:['अ','ा'], e:['ए','े'], i:['इ','ि'], o:['ओ','ो'], u:['उ','ु'] };
  const INDEP_FOR_MATRA = { 'े':'ए','ो':'ओ','ू':'ऊ','ि':'इ','ा':'आ','ी':'ई' };

  function englishToDevanagari(word) {
    const w = String(word).toLowerCase();
    let out = '';
    let pending = null;
    let i = 0;
    while (i < w.length) {
      let matched = false;
      for (const [latin, cons, vowel] of EN_DIGRAPHS) {
        if (w.startsWith(latin, i)) {
          if (cons) {
            if (pending) out += pending + VIRAMA;
            pending = cons;
          } else if (vowel) {
            if (pending) { out += pending + (INDEP_FOR_MATRA[{'ई':'ी','ऊ':'ू','औ':'ौ','ओ':'ो','ए':'े'}[vowel]] || ''); pending = null; }
            else out += vowel;
          }
          i += latin.length;
          matched = true;
          break;
        }
      }
      if (matched) continue;
      const ch = w[i];
      if (ch === 'e' && i === w.length - 1 && pending) { i += 1; continue; }
      if (EN_SINGLE[ch]) {
        if (pending) out += pending + VIRAMA;
        pending = EN_SINGLE[ch];
        i += 1;
        continue;
      }
      if (EN_VOWELS[ch]) {
        const [indep, matra] = EN_VOWELS[ch];
        if (pending) { out += pending + matra; pending = null; } else out += indep;
        i += 1;
        continue;
      }
      if (ch === '-' || ch === "'") {
        if (pending) { out += pending; pending = null; }
        i += 1;
        continue;
      }
      if (pending) { out += pending; pending = null; }
      out += ch;
      i += 1;
    }
    if (pending) out += pending;
    return out;
  }

  // ---------------------------------------------------------------- English
  const CONTRACTIONS = {
    "i'm":'i am',"i've":'i have',"i'll":'i will',"i'd":'i would',
    "you're":'you are',"you've":'you have',"you'll":'you will',"you'd":'you would',
    "he's":'he is',"she's":'she is',"it's":'it is',"that's":'that is',
    "there's":'there is',"what's":'what is',"who's":'who is',"where's":'where is',
    "we're":'we are',"we've":'we have',"we'll":'we will',"we'd":'we would',
    "they're":'they are',"they've":'they have',"they'll":'they will',"they'd":'they would',
    "isn't":'is not',"aren't":'are not',"wasn't":'was not',"weren't":'were not',
    "don't":'do not',"doesn't":'does not',"didn't":'did not',
    "haven't":'have not',"hasn't":'has not',"hadn't":'had not',
    "won't":'will not',"wouldn't":'would not',"can't":'can not',"cannot":'can not',
    "couldn't":'could not',"shouldn't":'should not',"mustn't":'must not',"let's":'let us'
  };

  const IRREGULAR_PLURALS = {
    people:'person',children:'child',men:'man',women:'woman',feet:'foot',teeth:'tooth',
    mice:'mouse',geese:'goose',knives:'knife',wives:'wife',lives:'life',leaves:'leaf',
    halves:'half',shelves:'shelf',wolves:'wolf',thieves:'thief'
  };

  const IRREGULAR_VERBS = {
    was:'be',were:'be',been:'be',am:'be',is:'be',are:'be',
    went:'go',gone:'go',did:'do',done:'do',had:'have',
    said:'say',made:'make',took:'take',taken:'take',came:'come',
    saw:'see',seen:'see',got:'get',gotten:'get',gave:'give',given:'give',
    told:'tell',thought:'think',bought:'buy',brought:'bring',found:'find',
    ate:'eat',eaten:'eat',drank:'drink',drunk:'drink',slept:'sleep',
    wrote:'write',written:'write',read:'read',ran:'run',sat:'sit',stood:'stand',
    spoke:'speak',spoken:'speak',knew:'know',known:'know',met:'meet',sent:'send',
    kept:'keep',left:'leave',felt:'feel',heard:'hear',held:'hold',lost:'lose',
    paid:'pay',put:'put',sold:'sell',understood:'understand',wore:'wear',worn:'wear',
    won:'win',taught:'teach',caught:'catch',fought:'fight',flew:'fly',flown:'fly',
    drove:'drive',driven:'drive',broke:'break',broken:'break',chose:'choose',
    chosen:'choose',began:'begin',begun:'begin',forgot:'forget',forgotten:'forget',
    grew:'grow',grown:'grow',threw:'throw',thrown:'throw',built:'build',
    became:'become',rose:'rise',risen:'rise',sang:'sing',sung:'sing',swam:'swim',
    swum:'swim',showed:'show',shown:'show',led:'lead',fed:'feed',hid:'hide',
    hidden:'hide',rode:'ride',ridden:'ride',stole:'steal',stolen:'steal',
    sank:'sink',sunk:'sink',has:'have',does:'do',goes:'go',says:'say',
    lain:'lie',laid:'lay'
  };

  const PARTICIPLE_ONLY = new Set(['been','gone','seen','taken','eaten','written','spoken',
    'known','drunk','worn','flown','driven','broken','chosen','begun','forgotten','grown',
    'thrown','risen','sung','swum','shown','hidden','ridden','stolen','sunk','done','gotten']);

  function expandContractions(text) {
    return text.replace(/[A-Za-z]+(?:['’][A-Za-z]+)?/g, m => CONTRACTIONS[m.toLowerCase()] || m);
  }

  function tokenizeEn(text) {
    const t = expandContractions(text.replace(/’/g, "'"));
    const re = /[A-Za-z]+(?:'[A-Za-z]+)?|\d+(?:[.,]\d+)*|[^\sA-Za-z\d]/g;
    const out = [];
    let m;
    while ((m = re.exec(t)) !== null) {
      const raw = m[0];
      const kind = /^[0-9]/.test(raw) ? 'number' : (/^[A-Za-z]/.test(raw) ? 'word' : 'punct');
      out.push({ text: raw, lower: raw.toLowerCase(), kind });
    }
    return out;
  }

  function lemmaCandidates(word) {
    const w = String(word).toLowerCase();
    const out = [[w, 'base']];
    const add = (lemma, tag) => { if (lemma && lemma.length >= 2) out.push([lemma, tag]); };
    if (IRREGULAR_PLURALS[w]) out.unshift([IRREGULAR_PLURALS[w], 'plural']);
    if (IRREGULAR_VERBS[w]) {
      const tag = PARTICIPLE_ONLY.has(w) ? 'participle'
        : (['am','is','are','was','were'].includes(w) ? 'copula' : 'past');
      out.unshift([IRREGULAR_VERBS[w], tag]);
    }
    if (/ies$/.test(w) && w.length > 4) add(w.slice(0, -3) + 'y', 'plural');
    if (/es$/.test(w)) { add(w.slice(0, -2), 'plural'); add(w.slice(0, -1), 'plural'); }
    if (/s$/.test(w) && !/ss$/.test(w)) add(w.slice(0, -1), 'plural');
    if (/ing$/.test(w) && w.length > 4) {
      const base = w.slice(0, -3);
      add(base, 'gerund'); add(base + 'e', 'gerund');
      if (base.length > 2 && base[base.length - 1] === base[base.length - 2]) add(base.slice(0, -1), 'gerund');
    }
    if (/ied$/.test(w) && w.length > 4) add(w.slice(0, -3) + 'y', 'past');
    if (/ed$/.test(w) && w.length > 3) {
      add(w.slice(0, -2), 'past'); add(w.slice(0, -1), 'past');
      if (w.length > 4 && w[w.length - 3] === w[w.length - 4]) add(w.slice(0, -3), 'past');
    }
    if (/er$/.test(w) && w.length > 4) { add(w.slice(0, -2), 'comparative'); add(w.slice(0, -1), 'comparative'); }
    if (/est$/.test(w) && w.length > 5) { add(w.slice(0, -3), 'superlative'); add(w.slice(0, -2), 'superlative'); }
    return out;
  }

  // ---------------------------------------------------------------- lexicon
  const POS_ORDER = { noun: 0, verb: 1, adj: 2, adv: 3, pron: 4 };

  function Lexicon(data) {
    const arr = (x) => Array.isArray(x) ? x : ((x && (x.entries || x.phrases || x.idioms)) || []);
    this.entries = arr(data.enHi);
    this.reverse = arr(data.hiEn);
    this.phrases = arr(data.phrases);
    this.idioms = arr(data.idioms);
    this.byEn = new Map();
    this.byHi = new Map();
    this.byHiExplicit = new Map();
    this.verbForms = new Map();
    this.byRoot = new Map();
    this.participles = new Map();

    for (const e of this.entries) {
      const k = String(e.en).toLowerCase();
      if (!this.byEn.has(k)) this.byEn.set(k, []);
      this.byEn.get(k).push(e);
      const h = e.hi;
      if (!this.byHi.has(h)) this.byHi.set(h, []);
      this.byHi.get(h).push(e);
      if (e.pos === 'verb' && e.root && !this.byRoot.has(e.root)) this.byRoot.set(e.root, e);
    }
    for (const e of this.reverse) if (!this.byHiExplicit.has(e.hi)) this.byHiExplicit.set(e.hi, e);
    this._indexVerbs();
    this._indexPhrases();
  }

  Lexicon.prototype._pick = function (list) {
    return list.slice().sort((a, b) => (POS_ORDER[a.pos] ?? 9) - (POS_ORDER[b.pos] ?? 9))[0];
  };

  Lexicon.prototype._addForm = function (form, entry, tense, gender, number, person) {
    if (!this.verbForms.has(form)) this.verbForms.set(form, []);
    const bucket = this.verbForms.get(form);
    if (!bucket.some(b => b.entry === entry && b.tense === tense && b.gender === gender && b.number === number && b.person === person)) {
      bucket.push({ entry, tense, gender, number, person });
    }
  };

  Lexicon.prototype._indexVerbs = function () {
    const TENSES = ['present_simple','present_continuous','present_perfect','past_simple',
      'past_continuous','past_perfect','future_simple','future_continuous'];
    for (const e of this.entries) {
      if (e.pos !== 'verb') continue;
      const verb = { hi: e.hi, root: e.root || e.hi, perfective: e.perfective || {}, transitivity: e.transitivity || 'transitive', en: e.en };
      for (const tense of TENSES) {
        for (const gender of ['m','f']) {
          for (const number of ['sg','pl']) {
            for (const person of ['1','2','3']) {
              this._addForm(morph.conjugate(verb, tense, person, gender, number, 'neutral', false, null, 'sg'),
                e, tense, gender, number, person);
            }
          }
        }
      }
      const root = verb.root;
      for (const gender of ['m','f']) {
        for (const number of ['sg','pl']) {
          const forms = {
            habitual: morph.habitual(root, gender, number),
            progressive: morph.progressive(root, gender, number),
            perfective: morph.perfective(verb, gender, number),
            infinitive: e.hi
          };
          for (const kind of Object.keys(forms)) {
            const f = forms[kind];
            if (!this.participles.has(f)) this.participles.set(f, []);
            this.participles.get(f).push({ entry: e, kind, gender, number });
          }
        }
      }
    }
  };

  Lexicon.prototype._indexPhrases = function () {
    this.phraseEn = new Map();
    this.phraseHi = new Map();
    for (const p of this.phrases) {
      if (p.en) this.phraseEn.set(p.en.toLowerCase().split(/\s+/).join(' '), p);
      if (p.hi) this.phraseHi.set(p.hi.split(/\s+/).join(' '), p);
    }
  };

  Lexicon.prototype.lookupEn = function (word) {
    const w = String(word).toLowerCase();
    if (this.byEn.has(w)) return [this._pick(this.byEn.get(w)), 'exact'];
    for (const [lemma, tag] of lemmaCandidates(w)) {
      if (lemma !== w && this.byEn.has(lemma)) return [this._pick(this.byEn.get(lemma)), tag];
    }
    if (/ly$/.test(w) && this.byEn.has(w.slice(0, -2))) return [this._pick(this.byEn.get(w.slice(0, -2))), 'adv'];
    return [null, 'unknown'];
  };

  Lexicon.prototype.verbEn = function (word) {
    const w = String(word).toLowerCase();
    if (this.byEn.has(w)) {
      const v = this.byEn.get(w).filter(e => e.pos === 'verb');
      if (v.length) return [v[0], 'exact'];
    }
    for (const [lemma, tag] of lemmaCandidates(w)) {
      if (lemma === w || tag === 'comparative' || tag === 'superlative') continue;
      if (this.byEn.has(lemma)) {
        const v = this.byEn.get(lemma).filter(e => e.pos === 'verb');
        if (v.length) return [v[0], tag];
      }
    }
    return [null, 'unknown'];
  };

  Lexicon.prototype.lookupHi = function (word) {
    if (this.byHiExplicit.has(word)) return [this.byHiExplicit.get(word), 'reverse-lexicon'];
    if (this.byHi.has(word)) return [this._pick(this.byHi.get(word)), 'exact'];
    for (const cand of hiCandidates(word)) {
      if (this.byHiExplicit.has(cand)) return [this.byHiExplicit.get(cand), 'inflected'];
      if (this.byHi.has(cand)) return [this._pick(this.byHi.get(cand)), 'inflected'];
    }
    return [null, 'unknown'];
  };

  function hiCandidates(word) {
    const out = [];
    for (const suffix of ['ियों','ियाँ','ों','ें','े','ी','ा','ाएँ']) {
      if (word.endsWith(suffix) && word.length > suffix.length + 1) {
        const stem = word.slice(0, -suffix.length);
        out.push(stem + (['े','ों'].includes(suffix) ? 'ा' : ''));
        out.push(stem);
      }
    }
    return out;
  }

  Lexicon.prototype.verbForm = function (form) {
    const rows = this.verbForms.get(form);
    return rows ? rows[0] : null;
  };

  Lexicon.prototype.participle = function (word) {
    const rows = this.participles.get(word);
    return rows ? rows[0] : null;
  };

  Lexicon.prototype.matchIdiom = function (words, dir) {
    const key = dir === 'hi' ? 'hi' : 'english';
    for (const n of [9,8,7,6,5,4,3,2]) {
      if (words.length < n) continue;
      const head = words.slice(0, n).map(w => w.toLowerCase().replace(/^[,\.!?।॥]+|[,\.!?।॥]+$/g, '')).join(' ');
      for (const idiom of this.idioms) {
        if (String(idiom[key] || '').toLowerCase().split(/\s+/).join(' ') === head) return [idiom, n];
      }
    }
    return [null, 0];
  };

  // ---------------------------------------------------------------- morphology
  const COPULA_PRESENT = { '1|sg':'हूँ','2|sg':'हो','3|sg':'है','1|pl':'हैं','2|pl':'हो','3|pl':'हैं' };
  const COPULA_PAST = { 'm|sg':'था','f|sg':'थी','m|pl':'थे','f|pl':'थीं' };
  const COPULA_FUTURE = {
    '1|sg|m':'होऊँगा','1|sg|f':'होऊँगी','2|sg|m':'होगा','2|sg|f':'होगी',
    '3|sg|m':'होगा','3|sg|f':'होगी','1|pl|m':'होंगे','1|pl|f':'होंगी',
    '2|pl|m':'होंगे','2|pl|f':'होंगी','3|pl|m':'होंगे','3|pl|f':'होंगी'
  };

  const morph = {
    habitual(root, gender, number) {
      if (number === 'pl') return root + (gender === 'm' ? 'ते' : 'ती');
      return root + (gender === 'm' ? 'ता' : 'ती');
    },
    progressive(root, gender, number) {
      const ending = { 'm|sg':'ा','f|sg':'ी','m|pl':'े','f|pl':'ी' }[gender + '|' + number];
      return root + ' रह' + ending;
    },
    perfective(verb, gender, number) {
      const forms = verb.perfective || {};
      const key = gender + '_' + number;
      return forms[key] || forms.m_sg || (verb.root || '') + 'ा';
    },
    future(root, person, gender, number, honorific) {
      const longRoot = /[ाईऊएओआ]$/.test(root);
      const vowel = longRoot ? 'ए' : 'े';
      if (person === '1' && number === 'sg') {
        if (longRoot) return root + (gender === 'm' ? 'ऊँगा' : 'ऊँगी');
        return root + (gender === 'm' ? 'ूँगा' : 'ूँगी');
      }
      if (number === 'pl') {
        return root + (longRoot ? 'एँगे' : 'ेंगे');
      }
      return root + vowel + (gender === 'm' ? 'गा' : 'गी');
    },
    imperative(root, level, politeForm) {
      if (level === 'intimate') return root;
      if (level === 'polite') return politeForm || (root + 'इए');
      if (root.endsWith('े')) return root.slice(0, -1) + 'ो';
      if (/[ाीूो]$/.test(root)) return root + 'ओ';
      return root + 'ो';
    },
    copula(tense, person, gender, number, honorific) {
      if (tense === 'present') {
        if (honorific === 'polite' && (person === '2' || person === '3')) return 'हैं';
        return COPULA_PRESENT[person + '|' + number] || 'है';
      }
      if (tense === 'past') return COPULA_PAST[gender + '|' + number] || 'था';
      if (tense === 'future') return COPULA_FUTURE[person + '|' + number + '|' + gender] || 'होगा';
      return '';
    },
    conjugate(verb, tense, person, gender, number, honorific, ergative, objectGender, objectNumber) {
      person = person || '3'; gender = gender || 'm'; number = number || 'sg';
      honorific = honorific || 'neutral'; objectNumber = objectNumber || 'sg';
      const root = verb.root || verb.hi;
      if (tense === 'imperative') {
        const level = ['intimate','polite'].includes(honorific) ? honorific : 'neutral';
        return morph.imperative(root, level, verb.imperative_polite);
      }
      if (tense === 'present_simple') return morph.habitual(root, gender, number) + ' ' + morph.copula('present', person, gender, number, honorific);
      if (tense === 'present_continuous') return morph.progressive(root, gender, number) + ' ' + morph.copula('present', person, gender, number, honorific);
      if (tense === 'present_perfect') {
        const pg = ergative ? (objectGender || 'm') : gender;
        const pn = ergative ? objectNumber : number;
        const part = morph.perfective(verb, pg, pn);
        const cop = ergative ? morph.copula('present', '3', pg, pn) : morph.copula('present', person, gender, number, honorific);
        return part + ' ' + cop;
      }
      if (tense === 'past_simple') {
        if (ergative) return morph.perfective(verb, objectGender || 'm', objectNumber);
        return morph.perfective(verb, gender, number);
      }
      if (tense === 'past_continuous') return morph.progressive(root, gender, number) + ' ' + morph.copula('past', person, gender, number);
      if (tense === 'past_perfect') {
        const pg = ergative ? (objectGender || 'm') : gender;
        const pn = ergative ? objectNumber : number;
        return morph.perfective(verb, pg, pn) + ' ' + morph.copula('past', person, gender, number);
      }
      if (tense === 'future_simple') return morph.future(root, person, gender, number, honorific);
      if (tense === 'future_continuous') return morph.progressive(root, gender, number) + ' ' + morph.copula('future', person, gender, number);
      return root;
    },
    plural(noun) {
      if (noun.plural) return noun.plural;
      const word = noun.hi;
      const gender = noun.gender || 'm';
      if (gender === 'm') {
        if (word.endsWith('ा')) return word.slice(0, -1) + 'े';
        if (word.endsWith('ो')) return word;
        if (/[ीू]$/.test(word)) return word;
        return word + 'ें';
      }
      if (word.endsWith('ी')) return word.slice(0, -1) + 'ियाँ';
      if (word.endsWith('ा')) return word.slice(0, -1) + 'ाएँ';
      return word + 'ें';
    },
    oblique(noun, number, gender) {
      gender = gender || noun.gender || 'm';
      if (number === 'pl') {
        const pl = morph.plural(noun);
        if (pl.endsWith('ें')) return pl.slice(0, -2) + 'ों';
        if (pl.endsWith('ाँ')) return pl.slice(0, -2) + 'ों';
        if (pl.endsWith('े') && gender === 'm') return pl.slice(0, -1) + 'ों';
        return pl;
      }
      const word = noun.hi;
      if (gender === 'm' && word.endsWith('ा')) return word.slice(0, -1) + 'े';
      return word;
    },
    genitive(gender, number) {
      if (number === 'pl' && gender === 'm') return 'के';
      if (gender === 'f') return 'की';
      if (number === 'pl') return 'के';
      return 'का';
    },
    adjective(adj, gender, number) {
      const word = adj.hi;
      if (!adj.declinable && !word.endsWith('ा')) return word;
      if (!word.endsWith('ा')) return word;
      const stem = word.slice(0, -1);
      if (gender === 'f') return stem + 'ी';
      if (number === 'pl') return stem + 'े';
      return word;
    }
  };

  // ---------------------------------------------------------------- helpers
  const WH_WORDS = { what:'क्या', who:'कौन', whom:'किसे', whose:'किसका', where:'कहाँ',
    when:'कब', why:'क्यों', how:'कैसे', which:'कौन-सा' };
  const DETERMINERS = new Set(['the','a','an','this','that','these','those','some','any',
    'every','each','all','no','my','your','his','her','its','our','their','much','many','few','little','several']);
  const POSSESSIVES = new Set(['my','your','his','her','its','our','their']);
  const AUXILIARIES = new Set(['is','am','are','was','were','be','been','being','have','has','had',
    'do','does','did','will','shall','would','should','can','could','may','might','must']);
  const MODALS = new Set(['can','could','may','might','must','should','would','will','shall']);
  const COPULA_FORMS = new Set(['is','am','are','was','were']);
  const NUMBER_VALUES = { zero:0,one:1,two:2,three:3,four:4,five:5,six:6,seven:7,eight:8,
    nine:9,ten:10,eleven:11,twelve:12,twenty:20,fifty:50,hundred:100,thousand:1000,million:1000000 };

  function emptyNP() { return { kind:'noun', entry:null, pronoun:null, det:'', possessive:null, adjs:[], number:'sg', gender:'m', person:'3', honorific:'neutral', proper:false, surface:'', count:null }; }
  function npEmpty(np) { return !(np.entry || np.pronoun || np.proper || np.adjs.length || np.count !== null); }

  // ---------------------------------------------------------------- en → hi
  function Translator(data) {
    this.data = data;
    this.lex = new Lexicon(data);
    this.pronouns = {};
    for (const row of data.pronouns) for (const form of row.en) this.pronouns[form] = row;
    this.pronounsHi = {};
    for (const row of data.pronouns) {
      this.pronounsHi[row.hi] = row;
      for (const k of Object.keys(row.forms || {})) this.pronounsHi[row.forms[k]] = this.pronounsHi[row.forms[k]] || row;
    }
    this.names = data.names.flat || {};
    this.preps = data.rules.prepositions || {};
  }

  Translator.prototype.translate = function (text, opts) {
    opts = opts || {};
    const src = opts.src || (devanagariRatio(text) >= 0.4 ? 'hi' : 'en');
    const tgt = opts.tgt || (src === 'en' ? 'hi' : 'en');
    const gender = opts.gender || 'm';
    const honorific = opts.honorific || 'neutral';
    const notes = [];
    const unknowns = [];
    const segments = [];
    const parts = [];
    let bareNames = 0;

    for (const sentence of splitSentences(text)) {
      const bare = this._bareName(sentence, src);
      if (bare !== null) { parts.push(bare); bareNames += 1; segments.push({ source: sentence, target: bare }); continue; }
      const idiom = this._idiom(sentence, src);
      if (idiom) { parts.push(idiom[0]); notes.push(idiom[1]); segments.push({ source: sentence, target: idiom[0] }); continue; }
      let out;
      if (src === 'en') {
        const phrase = this._phraseEn(sentence);
        if (phrase) { out = phrase; notes.push('phrase memory hit'); }
        else out = this.enToHi(sentence, gender, honorific, notes, unknowns);
      } else {
        const phrase = this._phraseHi(sentence);
        if (phrase) { out = phrase; notes.push('phrase memory hit'); }
        else out = this.hiToEn(sentence, notes, unknowns);
      }
      if (src === 'en' && sentence.trim().endsWith('?') && !out.endsWith('?')) {
        out = out.replace(/[।.\s]+$/, '') + '?';
      }
      segments.push({ source: sentence, target: out });
      parts.push(out);
    }

    let joined = parts.join(' ');
    if (src === 'en' && !(bareNames && bareNames === parts.length)) joined = punctuateHindi(joined);
    const roman = opts.roman ? toIast(joined) : '';
    return { source: text, text: joined, src, tgt, roman, notes: dedupe(notes), unknowns: dedupe(unknowns), segments };
  };

  function splitSentences(text) {
    return text.trim().split(/(?<=[.!?।॥])\s+/).filter(s => s.trim());
  }
  function punctuateHindi(text) {
    text = text.trim();
    if (!text) return text;
    if (text.endsWith('?')) return text;
    if (text.endsWith('!')) return text;
    if (text.endsWith('।')) return text;
    return text.replace(/[.\s]+$/, '') + '।';
  }
  function dedupe(list) { return [...new Set(list)]; }
  function devanagariRatio(text) {
    const letters = [...text].filter(c => /\p{L}/u.test(c));
    if (!letters.length) return 0;
    return letters.filter(c => c >= '\u0900' && c <= '\u097F').length / letters.length;
  }

  Translator.prototype._bareName = function (sentence, src) {
    const stripped = sentence.replace(/^[\s.,!?।॥]+|[\s.,!?।॥]+$/g, '');
    const words = stripped.split(/\s+/);
    if (words.length > 3) return null;
    if (src === 'en') {
      const v = this.names[stripped.toLowerCase()];
      return v === undefined ? null : v;
    }
    for (const en of Object.keys(this.names)) {
      if (this.names[en] === stripped) return en.replace(/\b\w/g, c => c.toUpperCase());
    }
    return null;
  };

  Translator.prototype._idiom = function (sentence, src) {
    if (src === 'en') {
      const words = tokenizeEn(sentence).filter(t => t.kind === 'word').map(t => t.lower);
      const [idiom, n] = this.lex.matchIdiom(words, 'en');
      if (idiom && n >= words.length) return [idiom.hi, `idiom: '${idiom.english}' → ${idiom.meaning} (शब्दार्थ: ${idiom.literal})`];
      return null;
    }
    const words = sentence.split(/\s+/).map(w => w.replace(/[।॥.,!?]/g, '')).filter(Boolean);
    const [idiom, n] = this.lex.matchIdiom(words, 'hi');
    if (idiom && n >= words.length) return [idiom.english, `मुहावरा: ${idiom.literal} → ${idiom.meaning}`];
    return null;
  };

  Translator.prototype._phraseEn = function (sentence) {
    const words = tokenizeEn(sentence).filter(t => t.kind === 'word').map(t => t.lower);
    const key = words.join(' ');
    const hit = this.lex.phraseEn.get(key);
    return hit ? hit.hi : null;
  };

  Translator.prototype._phraseHi = function (sentence) {
    const words = sentence.replace(/[।॥.,!?]/g, '').trim().split(/\s+/);
    const hit = this.lex.phraseHi.get(words.join(' '));
    return hit ? hit.en : null;
  };

  // --- English parsing ---------------------------------------------------
  Translator.prototype.enToHi = function (sentence, speakerGender, honorific, notes, unknowns) {
    const tokens = tokenizeEn(sentence).filter(t => t.kind === 'word' || t.text === '?' || t.text === '!');
    let words = tokens.filter(t => t.kind === 'word').map(t => t.lower);
    if (!words.length) return '';
    let question = null;
    if (tokens.some(t => t.text === '?')) question = 'क्या';
    if (WH_WORDS[words[0]]) { question = WH_WORDS[words[0]]; words = words.slice(1); }

    const [mainIdx, start, end] = this._findVerbGroup(words);
    if (mainIdx === null) {
      const pred = this._parseNP(words, 0)[0];
      const out = [this._renderNP(pred, 'dir', speakerGender, honorific, notes)];
      out.push(morph.copula('present', '3', 'm', 'sg'));
      return out.filter(Boolean).join(' ');
    }

    const mainWord = words[mainIdx];
    let [entry, tag] = this.lex.verbEn(mainWord);
    if (!entry && AUXILIARIES.has(mainWord)) [entry, tag] = this.lex.lookupEn('be');
    const aux = words.slice(start, end).filter(w => w !== mainWord);
    let tense = this._tense(aux, mainWord, tag);
    const negative = aux.includes('not') || words.includes('never');
    const modal = [...MODALS].find(m => aux.includes(m)) || null;
    let copula = false;
    if (entry && entry.en === 'be' && COPULA_FORMS.has(mainWord) && !aux.some(a => a !== 'not')) {
      copula = true;
      tense = (mainWord === 'was' || mainWord === 'were') ? 'past_simple' : 'present_simple';
    }
    const imperative = !words.slice(0, start).filter(w => !['please','kindly','just'].includes(w)).length
      && tense === 'present_simple' && !copula;

    let subject = null;
    if (!imperative) {
      const subjWords = words.slice(0, start);
      if (subjWords.length) subject = this._parseNP(subjWords, 0)[0];
    }
    let restStart = end;
    if ((!subject || npEmpty(subject)) && question) {
      const subjWords = words.slice(end);
      if (subjWords.length) { subject = this._parseNP(subjWords, 0)[0]; restStart = words.length; }
    }
    if (!subject || npEmpty(subject)) subject = { kind:'pron', pronoun:this.pronouns['they'], person:'3', number:'pl', gender:'m', honorific:'neutral', adjs:[], possessive:null, entry:null, det:'', proper:false, surface:'', count:null };

    const objects = [];
    let predicateNP = null, predicateAdj = null, predicatePP = null;
    const adverbs = [];
    const rest = words.slice(restStart);
    let i = 0;
    while (i < rest.length) {
      const w = rest[i];
      if (this.preps[w] !== undefined || w === 'of') {
        const [np, ni] = this._parseNP(rest, i + 1);
        if (!npEmpty(np)) {
          const pp = { prep: w, np };
          if (copula && !predicatePP && !objects.length) predicatePP = pp; else objects.push(pp);
        }
        i = Math.max(ni, i + 1);
        continue;
      }
      const [adv, advTag] = this.lex.lookupEn(w);
      if (adv && adv.pos === 'adv') { adverbs.push(adv.hi); i += 1; continue; }
      const [np, ni] = this._parseNP(rest, i);
      if (ni === i) { i += 1; continue; }
      i = ni;
      if (npEmpty(np)) continue;
      if (copula && !predicateNP && !objects.length) {
        if (!np.entry && np.adjs.length) predicateAdj = np.adjs[0];
        else predicateNP = np;
      } else objects.push(np);
    }

    // special clause frames
    if (entry && !copula && objects.length) {
      const special = this._special(entry, tense, subject, objects[0], negative, speakerGender, honorific, notes);
      if (special) return special;
    }

    const ergative = entry && !copula && ['transitive','ditransitive'].includes(entry.transitivity)
      && ['past_simple','past_perfect','present_perfect'].includes(tense) && !imperative;

    const parts = [];
    if (question) parts.push(question);
    if (!imperative) parts.push(this._renderNP(subject, ergative ? 'erg' : 'dir', speakerGender, honorific, notes));
    parts.push(...adverbs);
    for (const obj of objects) {
      if (obj.prep) parts.push(this._renderPP(obj, speakerGender, honorific, notes));
      else parts.push(this._renderNP(obj, this._needsDat(obj) ? 'dat' : 'dir', speakerGender, honorific, notes));
    }

    if (copula) {
      let predicate = '';
      if (predicatePP) predicate = this._renderPP(predicatePP, speakerGender, honorific, notes);
      else if (predicateNP) predicate = this._renderNP(predicateNP, 'dir', speakerGender, honorific, notes);
      else if (predicateAdj) {
        const g = subject.person === '1' ? speakerGender : subject.gender;
        predicate = morph.adjective(predicateAdj, g, subject.number);
      }
      if (predicate) parts.push(predicate);
      if (negative) parts.push('नहीं');
      const g = subject.person === '1' ? speakerGender : subject.gender;
      parts.push(morph.copula(tense.startsWith('past') ? 'past' : 'present', subject.person, g, subject.number, subject.honorific));
      return parts.filter(Boolean).join(' ').replace(/\s+/g, ' ').trim();
    }

    if (negative) parts.push('नहीं');
    if (entry) parts.push(this._verbPhrase(entry, tense, modal, subject, objects, speakerGender, honorific, ergative, imperative));
    return parts.filter(Boolean).join(' ').replace(/\s+/g, ' ').trim();
  };

  Translator.prototype._findVerbGroup = function (words) {
    const verbAt = [];
    for (let i = 0; i < words.length; i++) {
      const [v] = this.lex.verbEn(words[i]);
      if (v) verbAt.push(i);
    }
    let mainIdx = null;
    for (const i of verbAt) {
      if (AUXILIARIES.has(words[i]) && verbAt.some(j => j > i)) continue;
      mainIdx = i; break;
    }
    if (mainIdx === null && verbAt.length) mainIdx = verbAt[0];
    if (mainIdx === null) {
      for (let i = 0; i < words.length; i++) if (AUXILIARIES.has(words[i])) { mainIdx = i; break; }
    }
    if (mainIdx === null) return [null, 0, 0];
    let start = mainIdx;
    while (start > 0 && (AUXILIARIES.has(words[start - 1]) || ['not','never','just','also'].includes(words[start - 1]))) start -= 1;
    let end = mainIdx + 1;
    while (end < words.length && (AUXILIARIES.has(words[end]) || words[end] === 'not')) end += 1;
    return [mainIdx, start, end];
  };

  Translator.prototype._tense = function (aux, mainWord, tag) {
    const has = new Set(aux);
    const gerund = tag === 'gerund' || /ing$/.test(mainWord);
    const participle = tag === 'past' || tag === 'participle';
    if (has.has('will') || has.has('shall')) return has.has('be') ? 'future_continuous' : 'future_simple';
    if (has.has('had')) return has.has('been') ? 'past_continuous' : 'past_perfect';
    if (has.has('have') || has.has('has')) return 'present_perfect';
    if ((has.has('is') || has.has('are') || has.has('am')) && gerund) return 'present_continuous';
    if ((has.has('was') || has.has('were')) && gerund) return 'past_continuous';
    if ((has.has('was') || has.has('were')) && participle) return 'past_simple';
    if ((has.has('is') || has.has('are') || has.has('am')) && participle) return 'present_perfect';
    if (has.has('was') || has.has('were')) return 'past_simple';
    if (has.has('is') || has.has('are') || has.has('am')) return 'present_simple';
    if (has.has('did') || participle || tag === 'past') return 'past_simple';
    return 'present_simple';
  };

  Translator.prototype._parseNP = function (words, i) {
    const np = emptyNP();
    while (i < words.length) {
      const w = words[i];
      if (DETERMINERS.has(w)) {
        if (['this','that','these','those'].includes(w)) {
          const nxt = words[i + 1] || '';
          const [nxtEntry] = nxt ? this.lex.lookupEn(nxt) : [null];
          const takesNoun = (nxtEntry && ['noun','adj'].includes(nxtEntry.pos)) || this.pronouns[nxt];
          if (!takesNoun) {
            const row = this.pronouns[w];
            if (row) {
              np.kind = 'pron'; np.pronoun = row; np.person = row.person || '3';
              np.number = ['these','those'].includes(w) ? 'pl' : (row.number || 'sg');
              np.gender = row.gender || 'm'; np.honorific = row.honorific || 'neutral';
              np.surface = w; i += 1; return [np, i];
            }
          }
        }
        if (POSSESSIVES.has(w)) {
          const nxt = words[i + 1] || '';
          const [nxtEntry] = nxt ? this.lex.lookupEn(nxt) : [null];
          const takesNoun = (nxtEntry && ['noun','adj'].includes(nxtEntry.pos)) || this.pronouns[nxt];
          if (!takesNoun && npEmpty(np)) {
            const row = this.pronouns[w];
            if (row) {
              np.kind = 'pron'; np.pronoun = row; np.person = row.person || '3';
              np.number = row.number || 'sg'; np.gender = row.gender || 'm';
              np.honorific = row.honorific || 'neutral'; np.surface = w;
              i += 1; return [np, i];
            }
          }
          np.possessive = { kind:'pron', pronoun:this.pronouns[w], adjs:[], entry:null, proper:false, count:null, possessive:null, det:'', number:'sg', gender:'m', person:'3', honorific:'neutral', surface:'' };
        }
        np.det = w;
        i += 1;
        continue;
      }
      if (this.pronouns[w]) {
        const row = this.pronouns[w];
        np.kind = 'pron'; np.pronoun = row; np.person = row.person || '3';
        np.number = row.number || 'sg'; np.gender = row.gender || 'm';
        np.honorific = row.honorific || 'neutral'; np.surface = w;
        i += 1; return [np, i];
      }
      if (/^\d+$/.test(w)) { np.count = parseInt(w, 10); i += 1; continue; }
      const [entry, tag] = this.lex.lookupEn(w);
      if (!entry) {
        if (npEmpty(np)) {
          np.proper = true; np.surface = w; np.gender = 'm'; i += 1;
          while (i < words.length && !this.lex.lookupEn(words[i])[0] && this.preps[words[i]] === undefined) {
            np.surface += ' ' + words[i]; i += 1;
          }
        }
        break;
      }
      if (entry.pos === 'adj') { np.adjs.push(entry); i += 1; continue; }
      if (entry.pos === 'num') { np.count = NUMBER_VALUES[String(entry.en).toLowerCase()] || np.count || 1; i += 1; continue; }
      if (entry.pos === 'noun') {
        np.entry = entry; np.gender = entry.gender || 'm';
        np.number = tag === 'plural' ? 'pl' : (entry.number || 'sg');
        np.surface = w; i += 1;
        if (words[i] === 'of') {
          const [inner, ni] = this._parseNP(words, i + 1);
          if (!npEmpty(inner)) { np.possessive = inner; i = ni; }
        }
        return [np, i];
      }
      if (entry.pos === 'adv') break;
      i += 1;
    }
    return [np, i];
  };

  Translator.prototype._needsDat = function (np) {
    if (np.kind === 'pron' && np.pronoun) return true;
    if (np.entry && (np.entry.tags || []).includes('human')) return true;
    return false;
  };

  Translator.prototype._pronounGen = function (np, gender, number) {
    const forms = (np.pronoun && np.pronoun.forms) || {};
    return forms['gen_' + gender + '_' + number] || forms.gen_m_sg || '';
  };

  Translator.prototype._renderNP = function (np, caseName, speakerGender, honorific, notes) {
    if (np.kind === 'pron' && np.pronoun) {
      const forms = np.pronoun.forms || {};
      if (caseName === 'gen') return this._pronounGen(np, 'm', 'sg');
      return forms[caseName] || np.pronoun.hi || '';
    }
    if (!np.entry && np.proper) {
      const key = np.surface.toLowerCase();
      if (this.names[key]) return this.names[key];
      if (notes) notes.push(`proper noun transliterated: ${np.surface}`);
      return englishToDevanagari(np.surface);
    }
    const words = [];
    if (np.possessive) {
      if (np.possessive.pronoun) words.push(this._pronounGen(np.possessive, np.gender, np.number));
      else {
        words.push(this._renderNP(np.possessive, 'dir', speakerGender, honorific, notes));
        words.push(morph.genitive(np.gender, np.number));
      }
    }
    if (np.count !== null) words.push(String(np.count));
    else if (np.det === 'a' || np.det === 'an') words.push('एक');
    else if (np.det === 'some' || np.det === 'any') words.push('कुछ');
    for (const adj of np.adjs) words.push(morph.adjective(adj, np.gender, np.number));
    if (np.entry) {
      if (caseName === 'obl' || caseName === 'dat') {
        words.push(morph.oblique(np.entry, np.number, np.gender));
        if (caseName === 'dat') words.push('को');
      } else if (np.number === 'pl') words.push(morph.plural(np.entry));
      else words.push(np.entry.hi);
    }
    return words.filter(Boolean).join(' ');
  };

  Translator.prototype._renderPP = function (pp, speakerGender, honorific, notes) {
    if (pp.prep === 'of') {
      const inner = this._renderNP(pp.np, 'dir', speakerGender, honorific, notes);
      return `${inner} ${morph.genitive(pp.np.gender, pp.np.number)}`;
    }
    const postp = this.preps[pp.prep] || 'में';
    if (['to','into'].includes(pp.prep) && (pp.np.proper || (pp.np.entry && (pp.np.entry.tags || []).includes('place')))) {
      return this._renderNP(pp.np, 'dir', speakerGender, honorific, notes);
    }
    const inner = this._renderNP(pp.np, 'obl', speakerGender, honorific, notes);
    return `${inner} ${postp}`.trim();
  };

  Translator.prototype._verbPhrase = function (entry, tense, modal, subject, objects, speakerGender, honorific, ergative, imperative) {
    const gender = subject.person === '1' ? speakerGender : subject.gender;
    const number = subject.number;
    const person = subject.person;
    const hon = ['2','3'].includes(person) ? (subject.honorific || honorific) : 'neutral';
    let objGender = null, objNumber = 'sg';
    if (ergative) {
      for (const comp of objects.slice().reverse()) {
        const target = comp.np || comp;
        if (target.entry) { objGender = target.gender; objNumber = target.number; break; }
      }
      if (!objGender) { objGender = 'm'; objNumber = 'sg'; }
    }
    if (imperative) return morph.conjugate(entry, 'imperative', person, gender, number, honorific === 'polite' ? 'polite' : 'neutral');
    if (modal === 'can' || modal === 'could' || modal === 'may' || modal === 'might') {
      const sak = { hi:'सकना', root:'सक', perfective:{ m_sg:'सका', f_sg:'सकी', m_pl:'सके', f_pl:'सकी' } };
      const main = morph.imperative(entry.root || entry.hi, 'intimate');
      return `${main} ${morph.conjugate(sak, 'present_simple', person, gender, number, hon)}`;
    }
    if (modal === 'must' || modal === 'should') {
      return `${morph.imperative(entry.root || entry.hi, 'intimate')} चाहिए`;
    }
    if (modal === 'would') return morph.conjugate(entry, 'future_simple', person, gender, number, hon);
    return morph.conjugate(entry, tense, person, gender, number, hon, ergative, objGender, objNumber);
  };

  Translator.prototype._special = function (entry, tense, subject, obj, negative, speakerGender, honorific, notes) {
    const lemma = entry.en;
    const target = obj.np || obj;
    if (!['like','love','enjoy','prefer','want','need','have'].includes(lemma)) return null;
    if (obj.prep) return null;
    const subjDat = this._renderNP(subject, 'dat', speakerGender, honorific, notes);
    const objTxt = this._renderNP(target, 'dir', speakerGender, honorific, notes);
    if (!objTxt) return null;
    if (['like','love','enjoy','prefer'].includes(lemma)) {
      notes.push('dative experiencer: पसंद होना');
      return [subjDat, objTxt, 'पसंद', negative ? 'नहीं' : '', 'है'].filter(Boolean).join(' ');
    }
    if (lemma === 'want') { notes.push('चाहिए construction'); return [subjDat, objTxt, negative ? 'नहीं' : '', 'चाहिए'].filter(Boolean).join(' '); }
    if (lemma === 'need') {
      notes.push('ज़रूरत construction');
      const gen = morph.genitive(target.gender || 'f', target.number || 'sg');
      return [subjDat, objTxt, gen, 'ज़रूरत', negative ? 'नहीं' : '', 'है'].filter(Boolean).join(' ');
    }
    if (lemma === 'have' && ['present_simple','past_simple','present_perfect'].includes(tense)) {
      notes.push('possession uses के पास');
      const poss = subject.kind === 'pron' ? this._pronounGen(subject, 'm', 'pl')
        : this._renderNP(subject, 'gen', speakerGender, honorific, notes);
      const cop = tense.startsWith('past')
        ? morph.copula('past', '3', target.gender || 'm', target.number || 'sg')
        : morph.copula('present', '3', target.gender || 'm', target.number || 'sg');
      return [poss, 'पास', objTxt, negative ? 'नहीं' : '', cop].filter(Boolean).join(' ');
    }
    return null;
  };

  // --- Hindi → English ---------------------------------------------------
  const POSTPOSITIONS = { 'में':'in','पर':'on','से':'from','को':'','तक':'until','का':'of','की':'of',
    'के':'of','ने':'','साथ':'with','लिए':'for','पास':'near','बाद':'after','पहले':'before',
    'नीचे':'under','ऊपर':'above','सामने':'in front of','पीछे':'behind','बीच':'between',
    'बारे':'about','द्वारा':'by','बिना':'without','अंदर':'inside','बाहर':'outside','ओर':'towards','तरफ़':'towards' };
  const HI_WH = { 'क्या':'what','कौन':'who','किसे':'whom','किसका':'whose','कहाँ':'where',
    'कब':'when','क्यों':'why','कैसे':'how','कितना':'how much','कितने':'how many' };
  const COPULA_SET = new Set(['हूँ','है','हैं','हो','था','थी','थे','थीं','होगा','होगी','होंगे','होऊँगा','होऊँगी','होता','होती','होते']);
  const COPULA_TENSE = { 'हूँ':'present','है':'present','हैं':'present','हो':'present',
    'था':'past','थी':'past','थे':'past','थीं':'past','होगा':'future','होगी':'future',
    'होंगे':'future','होऊँगा':'future','होऊँगी':'future' };
  const SPECIAL_MARKERS = { 'पसंद':'like','चाहिए':'want','ज़रूरत':'need','ज़रुरत':'need' };
  const PRONOUN_EN = { '1|sg':'I','1|pl':'we','2|sg':'you','2|pl':'you','3|sg|m':'he','3|sg|f':'she','3|sg':'it','3|pl':'they' };
  const OBJECTIVE = { I:'me', he:'him', she:'her', they:'them', we:'us', it:'it', you:'you' };
  const IRREGULAR_PAST_EN = { be:['was','been'],have:['had','had'],do:['did','done'],go:['went','gone'],
    say:['said','said'],make:['made','made'],take:['took','taken'],come:['came','come'],
    see:['saw','seen'],get:['got','got'],give:['gave','given'],tell:['told','told'],
    think:['thought','thought'],buy:['bought','bought'],bring:['brought','brought'],
    find:['found','found'],eat:['ate','eaten'],drink:['drank','drunk'],sleep:['slept','slept'],
    write:['wrote','written'],read:['read','read'],run:['ran','run'],sit:['sat','sat'],
    speak:['spoke','spoken'],know:['knew','known'],meet:['met','met'],send:['sent','sent'],
    keep:['kept','kept'],leave:['left','left'],feel:['felt','felt'],hear:['heard','heard'],
    hold:['held','held'],lose:['lost','lost'],pay:['paid','paid'],put:['put','put'],
    sell:['sold','sold'],understand:['understood','understood'],wear:['wore','worn'],
    win:['won','won'],teach:['taught','taught'],catch:['caught','caught'],fight:['fought','fought'],
    fly:['flew','flown'],drive:['drove','driven'],break:['broke','broken'],choose:['chose','chosen'],
    begin:['began','begun'],forget:['forgot','forgotten'],grow:['grew','grown'],
    throw:['threw','thrown'],build:['built','built'],become:['became','become'],
    rise:['rose','risen'],sing:['sang','sung'],swim:['swam','swum'],show:['showed','shown'],
    lead:['led','led'],feed:['fed','fed'],hide:['hid','hidden'],ride:['rode','ridden'],
    steal:['stole','stolen'],sink:['sank','sunk'],lie:['lay','lain'],lay:['laid','laid'] };
  const MASS_HINTS = new Set(['water','milk','tea','coffee','rice','money','food','music','news','paper','salt','sugar','oil','bread','hair','blood']);
  const MOTION_VERBS = new Set(['go','come','arrive','return','travel','fly','run','walk','climb','leave','move','drive']);

  function thirdPerson(form) {
    if (form === 'be') return 'is';
    if (form === 'have') return 'has';
    if (form === 'do') return 'does';
    if (form === 'go') return 'goes';
    if (/(s|sh|ch|x|z|o)$/.test(form)) return form + 'es';
    if (/y$/.test(form) && form.length > 1 && !/[aeiou]/.test(form[form.length - 2])) return form.slice(0, -1) + 'ies';
    return form + 's';
  }
  function pastOf(form) {
    if (IRREGULAR_PAST_EN[form]) return IRREGULAR_PAST_EN[form][0];
    if (form.endsWith('e')) return form + 'd';
    if (/y$/.test(form) && form.length > 1 && !/[aeiou]/.test(form[form.length - 2])) return form.slice(0, -1) + 'ied';
    return form + 'ed';
  }
  function participleOf(form) {
    if (IRREGULAR_PAST_EN[form]) return IRREGULAR_PAST_EN[form][1];
    return pastOf(form);
  }
  function gerundOf(form) {
    if (form === 'be') return 'being';
    if (form.endsWith('ie')) return form.slice(0, -2) + 'ying';
    if (form.endsWith('e') && !form.endsWith('ee')) return form.slice(0, -1) + 'ing';
    return form + 'ing';
  }
  function pluralEn(word) {
    const irregular = { person:'people',child:'children',man:'men',woman:'women',foot:'feet',tooth:'teeth',mouse:'mice',knife:'knives',leaf:'leaves' };
    if (irregular[word]) return irregular[word];
    if (/y$/.test(word) && word.length > 1 && !/[aeiou]/.test(word[word.length - 2])) return word.slice(0, -1) + 'ies';
    if (/(s|sh|ch|x|z)$/.test(word)) return word + 'es';
    return word + 's';
  }

  Translator.prototype.hiToEn = function (sentence, notes, unknowns) {
    let words = sentence.split(/\s+/).map(w => w.replace(/[।॥?!.,]/g, '')).filter(Boolean);
    if (!words.length) return '';
    let question = null;
    if (words[0] === 'क्या' && words.length > 1) { question = 'yesno'; words = words.slice(1); }
    for (const w of words) {
      if (HI_WH[w] && w !== 'क्या') { question = HI_WH[w]; words = words.filter(x => x !== w); break; }
    }
    const negative = words.includes('नहीं') || words.includes('मत');
    words = words.filter(w => w !== 'नहीं' && w !== 'मत');

    let special = null;
    for (const w of words.slice()) {
      if (SPECIAL_MARKERS[w]) { special = SPECIAL_MARKERS[w]; words = words.filter(x => x !== w); break; }
    }
    if (special === 'like') words = words.filter(w => w !== 'पसंद');

    const verbWords = [];
    while (words.length && this._verbish(words[words.length - 1]) && verbWords.length < 4) verbWords.unshift(words.pop());

    let modal = null, verb = null, tense = 'present_simple', verbGender = null;
    if (verbWords.length && /^सक/.test(verbWords[0]) && words.length) {
      const rootEntry = this.lex.byRoot.get(words[words.length - 1]);
      if (rootEntry) { words.pop(); modal = 'can'; verb = rootEntry; tense = 'present_simple'; verbWords.length = 0; }
    }
    if (!verb && verbWords.length && ['रहा','रही','रहे'].includes(verbWords[0]) && words.length) {
      const rootEntry = this.lex.byRoot.get(words[words.length - 1]);
      if (rootEntry) {
        words.pop(); verb = rootEntry;
        const ct = COPULA_TENSE[verbWords[verbWords.length - 1]] || 'present';
        tense = ct === 'present' ? 'present_continuous' : (ct === 'past' ? 'past_continuous' : 'future_continuous');
        verbWords.length = 0;
      }
    }
    if (verbWords.length) {
      const r = this._readVerbGroup(verbWords);
      verb = r.entry; tense = r.tense; verbGender = r.gender;
    }
    let lemma = verb ? verb.en : 'be';
    if (special) {
      const e = this.lex.lookupEn(special)[0];
      if (e) { verb = e; lemma = special; }
      if (tense.startsWith('past')) tense = 'past_simple';
    }

    const chunks = this._chunk(words);
    let subject = null;
    const objects = [];
    const adverbs = [];
    let predicateAdj = null;
    for (const c of chunks) {
      if (!c.entry && !c.pronoun && !c.proper && !c.adjective && c.count === null) continue;
      if (c.entry && c.entry.pos === 'adv') { adverbs.push(c.entry.en); continue; }
      if (c.adjective && subject) { predicateAdj = c.adjective; continue; }
      if (!subject && (c.postposition === null || c.postposition === 'ने')) { subject = c; continue; }
      objects.push(c);
    }
    if (!subject && objects.length) subject = objects.shift();

    const subj = this._subjectEn(subject, verb, verbGender, question);
    const parts = [];
    if (question && question !== 'yesno') {
      parts.push(question);
      if (lemma === 'be') { parts.push(this._englishVerb('be', tense, subj.person, subj.number, negative)); parts.push(subj.text); }
      else {
        const aux = (subj.person === '3' && subj.number === 'sg') ? 'does' : (tense.startsWith('present') ? 'do' : 'did');
        parts.push(aux, subj.text, lemma);
      }
      for (const o of objects) parts.push(this._chunkEn(o, false, MOTION_VERBS.has(lemma)));
      parts.push(...adverbs);
      return (parts.filter(Boolean).join(' ').replace(/^\w/, c => c.toUpperCase()) + '?');
    }
    parts.push(subj.text);
    let vp = this._englishVerb(lemma, tense, subj.person, subj.number, negative);
    if (modal === 'can') vp = (negative ? 'can not ' : 'can ') + lemma;
    parts.push(vp);
    for (const o of objects) parts.push(this._chunkEn(o, false, MOTION_VERBS.has(lemma)));
    parts.push(...adverbs);
    if (predicateAdj) parts.push(predicateAdj.en);
    let sentenceOut = parts.filter(Boolean).join(' ').replace(/\s+/g, ' ').trim();
    sentenceOut = sentenceOut.charAt(0).toUpperCase() + sentenceOut.slice(1);
    return sentenceOut + (question ? '?' : '.');
  };

  Translator.prototype._verbish = function (word) {
    return COPULA_SET.has(word) || ['रहा','रही','रहे','सकता','सकती','सकते','चाहिए'].includes(word)
      || !!this.lex.verbForm(word) || !!this.lex.participle(word);
  };

  Translator.prototype._readVerbGroup = function (group) {
    if (!group.length) return { entry:null, tense:'present_simple', gender:null };
    const aux = COPULA_SET.has(group[group.length - 1]) ? group[group.length - 1] : null;
    const body = aux ? group.slice(0, -1) : group;
    const copulaTense = aux ? COPULA_TENSE[aux] : null;
    let gender = null;
    for (let i = 0; i < body.length; i++) {
      if (['रहा','रही','रहे'].includes(body[i]) && i > 0) {
        const info = this.lex.participle(body[i - 1]);
        if (info) {
          const t = { present:'present_continuous', past:'past_continuous', future:'future_continuous' }[copulaTense] || 'present_continuous';
          return { entry: info.entry, tense: t, gender: info.gender };
        }
      }
    }
    for (const w of body.slice().reverse()) {
      const info = this.lex.participle(w);
      if (info) {
        gender = info.gender;
        if (info.kind === 'habitual') return { entry: info.entry, tense:'present_simple', gender };
        if (info.kind === 'perfective') {
          if (copulaTense === 'present') return { entry: info.entry, tense:'present_perfect', gender };
          if (copulaTense === 'past') return { entry: info.entry, tense:'past_perfect', gender };
          return { entry: info.entry, tense:'past_simple', gender };
        }
        if (info.kind === 'infinitive') return { entry: info.entry, tense:'present_simple', gender };
      }
      const row = this.lex.verbForm(w);
      if (row) return { entry: row.entry, tense: row.tense, gender: row.gender };
    }
    return { entry: null, tense: copulaTense === 'past' ? 'past_simple' : 'present_simple', gender };
  };

  Translator.prototype._isGenitiveForm = function (word) {
    const row = this.pronounsHi[word];
    if (!row) return false;
    const forms = row.forms || {};
    return ['gen_m_sg','gen_f_sg','gen_m_pl','gen_f_pl'].some(k => forms[k] === word);
  };

  Translator.prototype._chunk = function (words) {
    const chunks = [];
    let cur = [];
    const flush = (postp) => { if (cur.length) { chunks.push(this._makeChunk(cur, postp)); cur = []; } };
    for (const w of words) {
      if (POSTPOSITIONS[w] !== undefined && cur.length) { chunks.push(this._makeChunk(cur, w)); cur = []; continue; }
      if (['और','लेकिन','या'].includes(w)) { flush(null); continue; }
      if (cur.length) {
        const [e1] = this.lex.lookupHi(w);
        const hasNoun = cur.some(x => { const [e] = this.lex.lookupHi(x); return e && e.pos === 'noun'; });
        if (e1 && e1.pos === 'noun' && hasNoun) { flush(null); }
      }
      if (this.pronounsHi[w] && !this._isGenitiveForm(w)) { flush(null); chunks.push(this._makeChunk([w], null)); continue; }
      cur.push(w);
    }
    flush(null);
    return chunks;
  };

  Translator.prototype._makeChunk = function (words, postp) {
    const chunk = { words: words.slice(), postposition: postp, entry:null, number:'sg',
      gender:'m', pronoun:null, count:null, proper:false, adjective:null, possessor:null };
    for (const w of words) {
      if (/^\d+$/.test(w)) chunk.count = parseInt(w, 10);
      else if (w === 'एक') chunk.count = 1;
    }
    for (const w of words) {
      if (this.pronounsHi[w]) {
        if (this._isGenitiveForm(w) && words.length > 1) { chunk.possessor = this.pronounsHi[w]; continue; }
        chunk.pronoun = this.pronounsHi[w];
        chunk.gender = chunk.pronoun.gender || 'm';
        chunk.number = chunk.pronoun.number || 'sg';
        return chunk;
      }
    }
    const content = words.filter(w => !['एक','वह','यह','ये','वे','इस','उस','कुछ','सब','हर'].includes(w));
    if (!content.length) return chunk;
    const head = content[content.length - 1];
    const [entry, tag] = this.lex.lookupHi(head);
    if (!entry) { chunk.proper = true; return chunk; }
    if (entry.pos === 'adj') { chunk.adjective = entry; return chunk; }
    chunk.entry = entry;
    if (entry.pos === 'noun') {
      chunk.gender = entry.gender || 'm';
      chunk.number = (tag === 'inflected' || head !== entry.hi) ? 'pl' : (entry.number || 'sg');
    }
    return chunk;
  };

  Translator.prototype._subjectEn = function (chunk, verb, verbGender, question) {
    if (!chunk) return { text:'it', person:'3', number:'sg' };
    if (chunk.pronoun) {
      const person = chunk.pronoun.person || '3';
      const number = chunk.pronoun.number || 'sg';
      const surface = (chunk.words || [])[0] || '';
      if (!verb && ['यह','ये'].includes(surface)) return { text:'this', person, number };
      if (!verb && ['वह','वे'].includes(surface)) return { text:'that', person, number };
      let gender = chunk.pronoun.gender || 'm';
      if (['वह','वे'].includes(surface) && verbGender) gender = verbGender;
      const key = `${person}|${number}${person === '3' ? '|' + gender : ''}`;
      const word = PRONOUN_EN[key] || PRONOUN_EN[`3|${number}`] || 'they';
      return { text: word, person, number };
    }
    return { text: this._chunkEn(chunk, true, false), person:'3', number: chunk.number || 'sg' };
  };

  Translator.prototype._chunkEn = function (chunk, subject, motion) {
    if (chunk.pronoun) {
      const person = chunk.pronoun.person || '3';
      const number = chunk.pronoun.number || 'sg';
      const en = chunk.pronoun.en || [];
      if (en.includes('this')) return 'this';
      if (en.includes('that')) return 'that';
      const word = person === '3'
        ? (PRONOUN_EN[`3|${number}|${chunk.pronoun.gender || 'm'}`] || 'they')
        : (PRONOUN_EN[`${person}|${number}`] || 'they');
      return subject ? word : (OBJECTIVE[word] || word);
    }
    if (!chunk.entry && chunk.proper) {
      const surface = (chunk.words || []).join(' ');
      let name = null;
      for (const en of Object.keys(this.names)) if (this.names[en] === surface) { name = en.replace(/\b\w/g, c => c.toUpperCase()); break; }
      if (!name) name = toIast(surface).replace(/^\w/, c => c.toUpperCase());
      return motion && chunk.postposition === null ? 'to ' + name : name;
    }
    if (chunk.adjective) return chunk.adjective.en;
    let prep = POSTPOSITIONS[chunk.postposition || ''] || '';
    if (chunk.postposition === null && motion && !chunk.possessor
        && (chunk.proper || (chunk.entry && (chunk.entry.tags || []).includes('place')))) prep = 'to';
    const words = [];
    if (chunk.possessor) {
      const en = chunk.possessor.en || [];
      words.push(['my','your','his','her','its','our','their'].find(f => en.includes(f)) || 'its');
    }
    if (chunk.count !== null) words.push(chunk.count === 1 ? 'a' : String(chunk.count));
    if (chunk.entry) {
      let english = chunk.entry.en;
      if (chunk.number === 'pl') english = pluralEn(english);
      else if (chunk.count === null && !chunk.possessor && !MASS_HINTS.has(english) && chunk.entry.pos === 'noun') english = 'the ' + english;
      words.push(english);
    }
    if (prep) words.unshift(prep);
    return words.join(' ');
  };

  Translator.prototype._englishVerb = function (lemma, tense, person, number, negative) {
    const isThird = person === '3' && number === 'sg';
    if (lemma === 'be') {
      if (tense.startsWith('future')) return `will ${negative ? 'not ' : ''}be`;
      let base;
      if (tense.startsWith('past')) base = number === 'sg' ? 'was' : 'were';
      else base = isThird ? 'is' : ((person === '1' && number === 'sg') ? 'am' : 'are');
      return negative ? base + ' not' : base;
    }
    if (tense === 'present_simple') return negative ? ((isThird ? 'does not ' : 'do not ') + lemma) : (isThird ? thirdPerson(lemma) : lemma);
    if (tense === 'present_continuous') {
      const aux = isThird ? 'is' : ((person === '1' && number === 'sg') ? 'am' : 'are');
      return `${aux} ${negative ? 'not ' : ''}${gerundOf(lemma)}`;
    }
    if (tense === 'present_perfect') return `${isThird ? 'has' : 'have'} ${negative ? 'not ' : ''}${participleOf(lemma)}`;
    if (tense === 'past_simple') return negative ? 'did not ' + lemma : pastOf(lemma);
    if (tense === 'past_continuous') return `${number === 'sg' ? 'was' : 'were'} ${negative ? 'not ' : ''}${gerundOf(lemma)}`;
    if (tense === 'past_perfect') return `had ${negative ? 'not ' : ''}${participleOf(lemma)}`;
    if (tense === 'future_simple') return `will ${negative ? 'not ' : ''}${lemma}`;
    if (tense === 'future_continuous') return `will ${negative ? 'not ' : ''}be ${gerundOf(lemma)}`;
    return lemma;
  };

  root.Polyglot = { Translator, toIast, englishToDevanagari, morph, Lexicon };
})(typeof window !== 'undefined' ? window : globalThis);
