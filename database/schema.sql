
-- ResearchOS v0.8
-- Personal Research Library Database

-- 1. Saved research papers

CREATE TABLE IF NOT EXISTS papers (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    openalex_id TEXT UNIQUE NOT NULL,
    title TEXT NOT NULL,
    publication_year INTEGER,
    journal TEXT,
    doi TEXT,
    pdf_url TEXT,
    citation_count INTEGER DEFAULT 0,

    reading_status TEXT DEFAULT 'to_read'
        CHECK (
            reading_status IN (
                'to_read', 'reading', 'completed'
            )
        ),

    saved_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);


-- 2. Research collections

CREATE TABLE IF NOT EXISTS collections (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,
    name TEXT UNIQUE NOT NULL,
    description TEXT,
    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);


-- 3. Collection and paper relationships

CREATE TABLE IF NOT EXISTS collection_papers (
    collection_id BIGINT NOT NULL
        REFERENCES collections(id) ON DELETE CASCADE,

    paper_id BIGINT NOT NULL
        REFERENCES papers(id) ON DELETE CASCADE,

    added_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,

    PRIMARY KEY (collection_id, paper_id)
);


-- 4. Personal research notes

CREATE TABLE IF NOT EXISTS notes (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    paper_id BIGINT NOT NULL
        REFERENCES papers(id) ON DELETE CASCADE,

    content TEXT NOT NULL,
    page_number INTEGER CHECK (page_number > 0),

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);


-- 5. AI-generated paper analyses

CREATE TABLE IF NOT EXISTS paper_analyses (
    id BIGINT GENERATED ALWAYS AS IDENTITY PRIMARY KEY,

    paper_id BIGINT NOT NULL
        REFERENCES papers(id) ON DELETE CASCADE,

    analysis_json JSONB NOT NULL,
    language TEXT NOT NULL DEFAULT 'English',
    explanation_level TEXT NOT NULL DEFAULT 'B1',
    model_name TEXT NOT NULL DEFAULT 'qwen3:4b',

    created_at TIMESTAMPTZ DEFAULT CURRENT_TIMESTAMP
);


-- Database indexes

CREATE INDEX IF NOT EXISTS idx_papers_status
ON papers(reading_status);

CREATE INDEX IF NOT EXISTS idx_notes_paper
ON notes(paper_id);

CREATE INDEX IF NOT EXISTS idx_analyses_paper
ON paper_analyses(paper_id);

CREATE INDEX IF NOT EXISTS idx_collection_papers_paper
ON collection_papers(paper_id);
