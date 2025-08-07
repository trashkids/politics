-- ============================================
-- 政治家発言追跡システム - データベーススキーマ
-- PostgreSQL / Supabase用
-- ============================================

-- 既存テーブルの削除（開発環境用）
-- DROP TABLE IF EXISTS consistency_analyses CASCADE;
-- DROP TABLE IF EXISTS x_posts CASCADE;
-- DROP TABLE IF EXISTS diet_speeches CASCADE;
-- DROP TABLE IF EXISTS analysis_queue CASCADE;
-- DROP TABLE IF EXISTS collection_logs CASCADE;
-- DROP TABLE IF EXISTS politicians CASCADE;

-- ============================================
-- 政治家マスタテーブル
-- ============================================
CREATE TABLE IF NOT EXISTS politicians (
    id SERIAL PRIMARY KEY,
    name VARCHAR(100) NOT NULL,
    party VARCHAR(100),
    x_username VARCHAR(50) UNIQUE,
    diet_member_id VARCHAR(50) UNIQUE,
    profile_image_url VARCHAR(500),
    description TEXT,
    is_active BOOLEAN DEFAULT TRUE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- インデックス
CREATE INDEX idx_politicians_name ON politicians(name);
CREATE INDEX idx_politicians_x_username ON politicians(x_username);
CREATE INDEX idx_politicians_diet_member_id ON politicians(diet_member_id);

-- ============================================
-- X（Twitter）投稿テーブル
-- ============================================
CREATE TABLE IF NOT EXISTS x_posts (
    id SERIAL PRIMARY KEY,
    politician_id INTEGER NOT NULL REFERENCES politicians(id) ON DELETE CASCADE,
    post_id VARCHAR(100) UNIQUE NOT NULL,
    content TEXT NOT NULL,
    posted_at TIMESTAMP NOT NULL,
    retweet_count INTEGER DEFAULT 0,
    like_count INTEGER DEFAULT 0,
    reply_count INTEGER DEFAULT 0,
    quote_count INTEGER DEFAULT 0,
    is_retweet BOOLEAN DEFAULT FALSE,
    is_deleted BOOLEAN DEFAULT FALSE,
    raw_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- インデックス
CREATE INDEX idx_x_posts_politician_id ON x_posts(politician_id);
CREATE INDEX idx_x_posts_post_id ON x_posts(post_id);
CREATE INDEX idx_x_posts_posted_at ON x_posts(posted_at);
CREATE INDEX idx_x_posts_politician_posted ON x_posts(politician_id, posted_at);

-- ============================================
-- 国会発言テーブル
-- ============================================
CREATE TABLE IF NOT EXISTS diet_speeches (
    id SERIAL PRIMARY KEY,
    politician_id INTEGER NOT NULL REFERENCES politicians(id) ON DELETE CASCADE,
    session_id VARCHAR(100) NOT NULL,
    meeting_name VARCHAR(200),
    issue_number VARCHAR(50),
    content TEXT NOT NULL,
    spoke_at TIMESTAMP NOT NULL,
    committee_name VARCHAR(200),
    speech_order INTEGER,
    speech_url VARCHAR(500),
    raw_data JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    -- 同一セッション、同一政治家、同一発言順序の重複を防ぐ
    CONSTRAINT uq_diet_speech UNIQUE (session_id, politician_id, speech_order)
);

-- インデックス
CREATE INDEX idx_diet_speeches_politician_id ON diet_speeches(politician_id);
CREATE INDEX idx_diet_speeches_session_id ON diet_speeches(session_id);
CREATE INDEX idx_diet_speeches_spoke_at ON diet_speeches(spoke_at);
CREATE INDEX idx_diet_speeches_politician_spoke ON diet_speeches(politician_id, spoke_at);

-- ============================================
-- 一貫性分析結果テーブル
-- ============================================
CREATE TABLE IF NOT EXISTS consistency_analyses (
    id SERIAL PRIMARY KEY,
    politician_id INTEGER NOT NULL REFERENCES politicians(id) ON DELETE CASCADE,
    topic VARCHAR(200) NOT NULL,
    topic_category VARCHAR(100),
    x_stance TEXT,
    diet_stance TEXT,
    consistency_score FLOAT NOT NULL CHECK (consistency_score >= 0 AND consistency_score <= 100),
    confidence_level FLOAT CHECK (confidence_level >= 0 AND confidence_level <= 1),
    analysis_details JSONB,
    analysis_version VARCHAR(20),
    analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    is_verified BOOLEAN DEFAULT FALSE,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- インデックス
CREATE INDEX idx_consistency_politician_id ON consistency_analyses(politician_id);
CREATE INDEX idx_consistency_topic ON consistency_analyses(topic);
CREATE INDEX idx_consistency_politician_topic ON consistency_analyses(politician_id, topic);
CREATE INDEX idx_consistency_score ON consistency_analyses(consistency_score);
CREATE INDEX idx_consistency_analyzed ON consistency_analyses(analyzed_at);

-- ============================================
-- データ収集ログテーブル
-- ============================================
CREATE TABLE IF NOT EXISTS collection_logs (
    id SERIAL PRIMARY KEY,
    source VARCHAR(50) NOT NULL CHECK (source IN ('x', 'diet')),
    status VARCHAR(20) NOT NULL CHECK (status IN ('success', 'partial', 'failed')),
    started_at TIMESTAMP NOT NULL,
    completed_at TIMESTAMP,
    records_collected INTEGER DEFAULT 0,
    error_message TEXT,
    details JSONB,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- インデックス
CREATE INDEX idx_collection_log_source ON collection_logs(source);
CREATE INDEX idx_collection_log_started ON collection_logs(started_at);
CREATE INDEX idx_collection_log_source_started ON collection_logs(source, started_at);

-- ============================================
-- 分析待ちキューテーブル
-- ============================================
CREATE TABLE IF NOT EXISTS analysis_queue (
    id SERIAL PRIMARY KEY,
    politician_id INTEGER NOT NULL REFERENCES politicians(id) ON DELETE CASCADE,
    topic VARCHAR(200),
    priority INTEGER DEFAULT 0,
    status VARCHAR(20) DEFAULT 'pending' CHECK (status IN ('pending', 'processing', 'completed', 'failed')),
    scheduled_at TIMESTAMP,
    started_at TIMESTAMP,
    completed_at TIMESTAMP,
    error_message TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
);

-- インデックス
CREATE INDEX idx_queue_politician_id ON analysis_queue(politician_id);
CREATE INDEX idx_queue_status ON analysis_queue(status);
CREATE INDEX idx_queue_priority ON analysis_queue(priority);
CREATE INDEX idx_queue_status_priority ON analysis_queue(status, priority);

-- ============================================
-- 更新日時自動更新トリガー
-- ============================================
CREATE OR REPLACE FUNCTION update_updated_at_column()
RETURNS TRIGGER AS $$
BEGIN
    NEW.updated_at = CURRENT_TIMESTAMP;
    RETURN NEW;
END;
$$ language 'plpgsql';

-- 各テーブルにトリガーを設定
CREATE TRIGGER update_politicians_updated_at BEFORE UPDATE ON politicians
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

CREATE TRIGGER update_consistency_analyses_updated_at BEFORE UPDATE ON consistency_analyses
    FOR EACH ROW EXECUTE FUNCTION update_updated_at_column();

-- ============================================
-- Row Level Security (RLS) 設定（Supabase用）
-- ============================================

-- RLSを有効化
ALTER TABLE politicians ENABLE ROW LEVEL SECURITY;
ALTER TABLE x_posts ENABLE ROW LEVEL SECURITY;
ALTER TABLE diet_speeches ENABLE ROW LEVEL SECURITY;
ALTER TABLE consistency_analyses ENABLE ROW LEVEL SECURITY;
ALTER TABLE collection_logs ENABLE ROW LEVEL SECURITY;
ALTER TABLE analysis_queue ENABLE ROW LEVEL SECURITY;

-- 読み取り専用ポリシー（全ユーザー）
CREATE POLICY "Public read access" ON politicians FOR SELECT USING (true);
CREATE POLICY "Public read access" ON x_posts FOR SELECT USING (true);
CREATE POLICY "Public read access" ON diet_speeches FOR SELECT USING (true);
CREATE POLICY "Public read access" ON consistency_analyses FOR SELECT USING (true);

-- 管理者のみ書き込み可能（サービスロールキー使用時）
-- 実際の運用では、認証されたユーザーの役割に基づいてポリシーを設定

-- ============================================
-- 初期データ投入
-- ============================================

-- サンプル政治家データ（実際のデータに置き換える必要あり）
INSERT INTO politicians (name, party, x_username, diet_member_id, description)
VALUES 
    ('岸田文雄', '自由民主党', 'kishida230', 'kishida_fumio', '第100・101代内閣総理大臣'),
    ('枝野幸男', '立憲民主党', 'edanoyukio0531', 'edano_yukio', '立憲民主党代表'),
    ('馬場伸幸', '日本維新の会', 'baba_ishin', 'baba_nobuyuki', '日本維新の会代表')
ON CONFLICT (x_username) DO NOTHING;

-- ============================================
-- ビューの作成（よく使用するクエリ用）
-- ============================================

-- 政治家ごとの最新投稿
CREATE OR REPLACE VIEW v_latest_posts AS
SELECT 
    p.id as politician_id,
    p.name,
    p.party,
    x.content,
    x.posted_at,
    x.like_count,
    x.retweet_count
FROM politicians p
LEFT JOIN LATERAL (
    SELECT * FROM x_posts 
    WHERE politician_id = p.id 
    ORDER BY posted_at DESC 
    LIMIT 5
) x ON true
WHERE p.is_active = true;

-- 政治家ごとの一貫性スコアサマリー
CREATE OR REPLACE VIEW v_consistency_summary AS
SELECT 
    p.id as politician_id,
    p.name,
    p.party,
    COUNT(ca.id) as analysis_count,
    AVG(ca.consistency_score) as avg_consistency_score,
    MIN(ca.consistency_score) as min_consistency_score,
    MAX(ca.consistency_score) as max_consistency_score
FROM politicians p
LEFT JOIN consistency_analyses ca ON p.id = ca.politician_id
WHERE p.is_active = true
GROUP BY p.id, p.name, p.party;

-- ============================================
-- 関数の作成
-- ============================================

-- 政治家の発言統計を取得する関数
CREATE OR REPLACE FUNCTION get_politician_stats(p_politician_id INTEGER)
RETURNS TABLE (
    total_x_posts INTEGER,
    total_diet_speeches INTEGER,
    total_analyses INTEGER,
    avg_consistency_score FLOAT,
    last_x_post_date TIMESTAMP,
    last_diet_speech_date TIMESTAMP
) AS $$
BEGIN
    RETURN QUERY
    SELECT 
        (SELECT COUNT(*) FROM x_posts WHERE politician_id = p_politician_id)::INTEGER,
        (SELECT COUNT(*) FROM diet_speeches WHERE politician_id = p_politician_id)::INTEGER,
        (SELECT COUNT(*) FROM consistency_analyses WHERE politician_id = p_politician_id)::INTEGER,
        (SELECT AVG(consistency_score) FROM consistency_analyses WHERE politician_id = p_politician_id)::FLOAT,
        (SELECT MAX(posted_at) FROM x_posts WHERE politician_id = p_politician_id),
        (SELECT MAX(spoke_at) FROM diet_speeches WHERE politician_id = p_politician_id);
END;
$$ LANGUAGE plpgsql;

-- ============================================
-- パフォーマンス最適化用の追加インデックス
-- ============================================

-- 複合インデックス（よく一緒に使われるカラム）
CREATE INDEX idx_x_posts_politician_deleted ON x_posts(politician_id, is_deleted) WHERE is_deleted = false;
CREATE INDEX idx_consistency_politician_verified ON consistency_analyses(politician_id, is_verified) WHERE is_verified = true;

-- 部分インデックス（特定条件でのクエリ高速化）
CREATE INDEX idx_active_politicians ON politicians(id) WHERE is_active = true;
CREATE INDEX idx_pending_queue ON analysis_queue(priority DESC, created_at) WHERE status = 'pending';

-- ============================================
-- 完了メッセージ
-- ============================================
-- データベーススキーマの作成が完了しました
