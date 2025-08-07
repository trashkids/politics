# 政治家発言追跡システム - 技術アーキテクチャ

## 概要
政治家の発言の一貫性を追跡・可視化するWebアプリケーションの技術仕様書です。

## 基本要件
- **開発言語**: Python + TypeScript
- **月額運用コスト**: 100ドル以内（実際は約52ドル）
- **設計方針**: できる限り簡素な構造

## データソース
1. **X (Twitter)**: 無料枠（月1,500ツイート）
2. **国会議事録API**: 無制限

## 技術スタック

### バックエンド
- **言語**: Python 3.11+
- **フレームワーク**: FastAPI
- **ORM**: SQLAlchemy
- **バリデーション**: Pydantic

### フロントエンド
- **言語**: TypeScript
- **フレームワーク**: Next.js 14 (App Router)
- **スタイリング**: Tailwind CSS
- **UIコンポーネント**: shadcn/ui

### インフラストラクチャ
- **バックエンドホスティング**: Render ($7/月)
- **データベース**: Supabase PostgreSQL ($25/月)
- **フロントエンドホスティング**: Vercel (無料枠)
- **LLM API**: OpenAI API ($20/月)
- **CI/CD**: GitHub Actions

## プロジェクト構造

```
politics/
├── backend/
│   ├── collectors/
│   │   ├── x_collector.py      # X API収集（月1,500ツイート制限）
│   │   └── diet_collector.py   # 国会議事録収集
│   ├── api/
│   │   └── main.py            # FastAPI エンドポイント
│   ├── db/
│   │   └── models.py          # SQLAlchemyモデル
│   └── analyzer/
│       └── consistency.py      # LLMによる一貫性分析
│
├── frontend/
│   ├── app/                   # Next.js App Router
│   │   ├── page.tsx          # トップページ
│   │   └── politician/[id]/  # 政治家個別ページ
│   └── components/
│       ├── Timeline.tsx      # 発言タイムライン
│       └── ConsistencyScore.tsx
│
├── scripts/
│   └── daily_collect.py      # 日次収集スクリプト
│
├── docker-compose.yml        # ローカル開発環境
└── .env.example             # 環境変数テンプレート
```

## データベース設計

### テーブル構造

```sql
-- 政治家マスタ
politicians (
  id SERIAL PRIMARY KEY,
  name VARCHAR(100) NOT NULL,
  party VARCHAR(100),
  x_username VARCHAR(50),
  diet_member_id VARCHAR(50),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

-- X投稿
x_posts (
  id SERIAL PRIMARY KEY,
  politician_id INTEGER REFERENCES politicians(id),
  post_id VARCHAR(100) UNIQUE,
  content TEXT,
  posted_at TIMESTAMP,
  retweet_count INTEGER,
  like_count INTEGER,
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

-- 国会発言
diet_speeches (
  id SERIAL PRIMARY KEY,
  politician_id INTEGER REFERENCES politicians(id),
  session_id VARCHAR(100),
  content TEXT,
  spoke_at TIMESTAMP,
  committee_name VARCHAR(200),
  created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)

-- 分析結果
consistency_analysis (
  id SERIAL PRIMARY KEY,
  politician_id INTEGER REFERENCES politicians(id),
  topic VARCHAR(200),
  x_stance TEXT,
  diet_stance TEXT,
  consistency_score FLOAT,
  analysis_details JSONB,
  analyzed_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
)
```

## API エンドポイント

### 公開API
- `GET /api/politicians` - 政治家一覧
- `GET /api/politicians/{id}` - 政治家詳細
- `GET /api/politicians/{id}/timeline` - 発言タイムライン
- `GET /api/politicians/{id}/consistency` - 一貫性分析結果
- `GET /api/search` - 発言検索

### 内部API
- `POST /internal/collect/x` - X収集実行
- `POST /internal/collect/diet` - 国会議事録収集実行
- `POST /internal/analyze` - 一貫性分析実行

## データ収集戦略

### X API（無料枠: 月1,500ツイート）
```
収集スケジュール:
- 1日: 政治家1-3の最新50ツイート（150件）
- 10日: 政治家4-6の最新50ツイート（150件）
- 20日: 政治家7-9の最新50ツイート（150件）
- 残り: 重要イベント時の追加収集用（1,050件）

対象: オリジナルツイートのみ（RTは除外）
```

### 国会議事録API（無制限）
```
収集スケジュール:
- 毎日実行: 前日の全発言を収集
- 対象議員の発言のみフィルタリング
```

## 一貫性分析ロジック

1. **トピック抽出**: LLMで発言からトピックを抽出
2. **スタンス分析**: 各トピックに対する立場を分析
3. **矛盾検出**: X発言と国会発言の立場を比較
4. **スコアリング**: 0-100点で一貫性を評価

## MVP機能

### Phase 1（必須機能）
- 政治家プロフィール表示
- X・国会発言のタイムライン表示
- トピック別の一貫性スコア
- 基本的な検索機能

### Phase 2（拡張機能）
- 詳細な分析レポート生成
- 発言の時系列変化グラフ
- メール/通知アラート
- API公開

## セキュリティ考慮事項

1. **API認証**: Supabase Auth使用
2. **レート制限**: 公開APIに制限実装
3. **データ保護**: 個人情報は保存しない
4. **HTTPS**: 全通信をSSL/TLS化

## パフォーマンス最適化

1. **キャッシュ戦略**
   - 静的ページ: ISR（24時間）
   - API応答: 1時間キャッシュ

2. **データベース最適化**
   - 適切なインデックス設定
   - 分析結果の事前計算

## 開発環境セットアップ

```bash
# 1. リポジトリクローン
git clone [repository-url]
cd politics

# 2. バックエンド環境構築
cd backend
python -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
pip install -r requirements.txt

# 3. フロントエンド環境構築
cd ../frontend
npm install

# 4. 環境変数設定
cp .env.example .env
# 必要な環境変数を設定

# 5. データベース初期化
cd ../backend
python scripts/init_db.py

# 6. 開発サーバー起動
# Terminal 1
cd backend && uvicorn api.main:app --reload

# Terminal 2
cd frontend && npm run dev
```

## デプロイ手順

1. **Supabase**: プロジェクト作成、接続情報取得
2. **Render**: バックエンドデプロイ、環境変数設定
3. **Vercel**: フロントエンドデプロイ、環境変数設定
4. **GitHub Actions**: CI/CD設定

## 今後の課題

- X API有料プランへの移行検討
- より高度な矛盾検出アルゴリズム
- 地方議員への拡張
- 多言語対応

## コスト内訳（月額）

| サービス | 用途 | 月額費用 |
|---------|------|----------|
| Render | バックエンドホスティング | $7 |
| Supabase | データベース + 認証 | $25 |
| Vercel | フロントエンド | $0（無料枠） |
| OpenAI API | 一貫性分析 | $20 |
| X API | ツイート収集 | $0（無料枠） |
| **合計** | | **$52** |
