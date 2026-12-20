-- Polyglotarium multilingual knowledge store (Cloudflare D1 / SQLite)
PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS language_packs (
  code TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  native_name TEXT NOT NULL,
  status TEXT NOT NULL CHECK (status IN ('curated','partial','scaffold','catalog_only')),
  profile_json TEXT NOT NULL,
  manifest_json TEXT NOT NULL,
  version TEXT NOT NULL DEFAULT '1',
  updated_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE IF NOT EXISTS data_sources (
  source_id TEXT PRIMARY KEY,
  name TEXT NOT NULL,
  url TEXT,
  license TEXT,
  attribution TEXT,
  revision TEXT,
  retrieved_at TEXT,
  transformation TEXT,
  notes TEXT
);

CREATE TABLE IF NOT EXISTS concepts (
  concept_id TEXT PRIMARY KEY,
  gloss_en TEXT NOT NULL,
  external_ids_json TEXT NOT NULL DEFAULT '{}',
  domain TEXT,
  status TEXT NOT NULL DEFAULT 'seed'
);

CREATE TABLE IF NOT EXISTS lexemes (
  lexeme_id TEXT PRIMARY KEY,
  concept_id TEXT NOT NULL REFERENCES concepts(concept_id) ON DELETE CASCADE,
  language_code TEXT NOT NULL REFERENCES language_packs(code),
  lemma TEXT NOT NULL,
  lemma_norm TEXT NOT NULL,
  reading TEXT,
  pos TEXT NOT NULL,
  sense_gloss TEXT,
  features_json TEXT NOT NULL DEFAULT '{}',
  confidence REAL NOT NULL DEFAULT 0.5 CHECK (confidence >= 0 AND confidence <= 1),
  evidence TEXT,
  source_id TEXT REFERENCES data_sources(source_id),
  review_status TEXT NOT NULL DEFAULT 'needs_review',
  UNIQUE(concept_id, language_code, lemma, pos)
);
CREATE INDEX IF NOT EXISTS idx_lexemes_lang_lemma ON lexemes(language_code, lemma_norm);
CREATE INDEX IF NOT EXISTS idx_lexemes_concept_lang ON lexemes(concept_id, language_code);
CREATE INDEX IF NOT EXISTS idx_lexemes_pos ON lexemes(language_code, pos);

CREATE TABLE IF NOT EXISTS translation_edges (
  edge_id TEXT PRIMARY KEY,
  source_lexeme_id TEXT NOT NULL REFERENCES lexemes(lexeme_id) ON DELETE CASCADE,
  target_lexeme_id TEXT NOT NULL REFERENCES lexemes(lexeme_id) ON DELETE CASCADE,
  relation TEXT NOT NULL DEFAULT 'translation_equivalent',
  confidence REAL NOT NULL DEFAULT 0.5 CHECK (confidence >= 0 AND confidence <= 1),
  context_json TEXT NOT NULL DEFAULT '{}',
  source_id TEXT REFERENCES data_sources(source_id),
  review_status TEXT NOT NULL DEFAULT 'needs_review',
  UNIQUE(source_lexeme_id, target_lexeme_id, relation)
);
CREATE INDEX IF NOT EXISTS idx_translation_edges_source ON translation_edges(source_lexeme_id);

CREATE TABLE IF NOT EXISTS grammar_rules (
  rule_id TEXT PRIMARY KEY,
  language_code TEXT NOT NULL REFERENCES language_packs(code),
  category TEXT NOT NULL,
  name TEXT NOT NULL,
  rule_json TEXT NOT NULL,
  examples_json TEXT NOT NULL DEFAULT '[]',
  source_id TEXT REFERENCES data_sources(source_id),
  confidence REAL NOT NULL DEFAULT 0.5,
  review_status TEXT NOT NULL DEFAULT 'needs_review'
);
CREATE INDEX IF NOT EXISTS idx_grammar_rules_lang_cat ON grammar_rules(language_code, category);

CREATE TABLE IF NOT EXISTS phrase_units (
  phrase_id TEXT PRIMARY KEY,
  language_code TEXT NOT NULL REFERENCES language_packs(code),
  text TEXT NOT NULL,
  normalized TEXT NOT NULL,
  phrase_type TEXT NOT NULL,
  concept_id TEXT REFERENCES concepts(concept_id),
  translation_group TEXT,
  pragmatic_notes_json TEXT NOT NULL DEFAULT '{}',
  source_id TEXT REFERENCES data_sources(source_id),
  review_status TEXT NOT NULL DEFAULT 'needs_review'
);
CREATE INDEX IF NOT EXISTS idx_phrase_units_lang_norm ON phrase_units(language_code, normalized);

CREATE TABLE IF NOT EXISTS aligned_segments (
  segment_id TEXT PRIMARY KEY,
  alignment_group TEXT NOT NULL,
  language_code TEXT NOT NULL REFERENCES language_packs(code),
  text TEXT NOT NULL,
  domain TEXT,
  register TEXT,
  source_id TEXT REFERENCES data_sources(source_id),
  license TEXT,
  quality_status TEXT NOT NULL DEFAULT 'needs_review',
  UNIQUE(alignment_group, language_code)
);
CREATE INDEX IF NOT EXISTS idx_aligned_segments_group ON aligned_segments(alignment_group);

CREATE TABLE IF NOT EXISTS evaluation_items (
  item_id TEXT PRIMARY KEY,
  source_language TEXT NOT NULL,
  target_language TEXT NOT NULL,
  source_text TEXT NOT NULL,
  reference_text TEXT NOT NULL,
  domain TEXT,
  phenomenon TEXT,
  reviewer_status TEXT NOT NULL DEFAULT 'pending',
  source_id TEXT REFERENCES data_sources(source_id)
);
