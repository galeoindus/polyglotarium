# Polyglotarium v5 language architecture

Every registered language is represented by an independent pack with the same module contract and language-specific contents. The module structure is deliberately shared; the actual phonology, orthography, morphology, grammar, syntax, semantics and pragmatic rules are not copied from another language.

## Universal layers

1. **Language registry** — language identifiers, names, script(s), family, direction, variety and readiness.
2. **Independent language packs** — language-specific knowledge and rules.
3. **Universal concept bridge** — stable language-neutral concept identifiers linked to lexicalizations and senses.
4. **Cross-language alignment** — explicit links between senses, grammar features and construction patterns; never simple spelling equality.
5. **Generation and transfer** — separate source analysis, concept transfer and target-language generation.
6. **Validation and coverage** — source provenance, rule tests, native-speaker review, regression data and readiness gates.

## The 29 language-pack modules

| Module | Scope |
|---|---|
| language identity | names, codes, family, varieties, scripts, locale and direction |
| alphabet system | letters, characters, graphemes, syllabaries/abugidas and ordering |
| phonemes | consonants, vowels, tone, length, allophones and contrast |
| prosody | stress, pitch accent, tone, rhythm and intonation |
| pronunciation | grapheme-to-sound rules and exceptions |
| orthography normalization | spelling, Unicode normalization, punctuation and text conventions |
| headwords | lemmas, parts of speech, inflectional class and attestations |
| senses | definitions, semantic roles, polysemy and usage labels |
| multiword expressions | collocations, phrasal verbs, compounds and fixed expressions |
| idioms | idiomatic meanings, literal meanings, examples and register |
| noun morphology | number, gender/class, case, classifiers and declension |
| verb morphology | tense, aspect, mood, voice, person, agreement and conjugation |
| derivation | prefixes, suffixes, infixes, reduplication, compounding and allomorphy |
| parts of speech | language-specific category inventory and diagnostics |
| pronouns | person, number, case, deixis, honorifics and politeness |
| particles and function words | adpositions, clitics, auxiliaries, conjunctions and particles |
| word order | canonical order, constituent placement and information structure |
| clauses | questions, negation, voice, relative, complement and subordinate clauses |
| concepts | language-neutral meaning identifiers and sense alignment |
| registers | formal/informal, honorific, domain and discourse conventions |
| named entities | personal names, places, institutions and transliteration policies |
| numerals and dates | number words, counters, dates, time, currencies and units |
| varieties | dialects, standards, regional forms and code-switching |
| sentence generation | target-language templates and inflection realization |
| transfer rules | source-to-concept and concept-to-target transformations |
| irregular forms | suppletion, exceptional paradigms and lexicalized patterns |
| test cases | gold examples, contrastive tests and regression evaluation |
| sources | Wikipedia and scholarly bibliography, licenses, revisions and reviewer notes |
| completeness | evidence quality, module states, gaps and readiness gates |

## Readiness policy

A pack is not translation-ready merely because its directories or research notes exist. Translation requires curated script handling, lexical senses, morphology, grammar, syntax, idioms/constructions where supported, generation rules and evaluation. In v5 the only enabled translation language codes are `en` and `hi`, and only the existing bounded en↔hi reference engine is active. The other packs are source-traceable research scaffolds.
