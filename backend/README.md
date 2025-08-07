# 政治家発言追跡システム - バックエンド

## 概要
FastAPIベースのRESTful APIサーバー。政治家の発言データの収集、保存、分析機能を提供します。

## 技術スタック
- **Python 3.11+**
- **FastAPI** - Webフレームワーク
- **SQLAlchemy** - ORM
- **PostgreSQL** - データベース
- **Redis** - キャッシュ
- **Celery** - タスクキュー
- **OpenAI API** - LLM分析

## プロジェクト構造
```
backend/
├── api/              # APIエンドポイント
│   └── main.py      # FastAPIアプリケーション
├── collectors/       # データ収集モジュール
│   ├── x_collector.py      # X (Twitter) API
│   └── diet_collector.py   # 国会議事録API
├── db/              # データベース関連
│   └── models.py    # SQLAlchemyモデル
├── analyzer/        # 分析モジュール
│   └── consistency.py    # 一貫性分析
├── requirements.txt # 依存関係
├── Dockerfile      # Docker設定
└── run_dev.sh      # 開発用起動スクリプト
```

## セットアップ

### 1. Python仮想環境の作成
```bash
cd backend
python3 -m venv venv
source venv/bin/activate  # Windows: venv\Scripts\activate
```

### 2. 依存関係のインストール
```bash
pip install -r requirements.txt
```

### 3. 環境変数の設定
```bash
cp ../.env.example .env
# .envファイルを編集して必要な環境変数を設定
```

### 4. 開発サーバーの起動
```bash
# 方法1: スクリプトを使用
./run_dev.sh

# 方法2: 直接起動
uvicorn api.main:app --reload --host 0.0.0.0 --port 8000
```

## Docker環境での起動
```bash
# プロジェクトルートから
docker-compose up backend
```

## APIドキュメント
サーバー起動後、以下のURLでアクセス可能：
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc
- **OpenAPI JSON**: http://localhost:8000/openapi.json

## エンドポイント一覧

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

### システムAPI
- `GET /` - ルートエンドポイント
- `GET /health` - ヘルスチェック
- `GET /api/info` - API情報

## テスト
```bash
# ユニットテスト実行
pytest

# カバレッジ付きテスト
pytest --cov=.

# 特定のテストのみ実行
pytest tests/test_api.py
```

## 開発ガイドライン

### コーディング規約
- **フォーマット**: Black
- **リンター**: Flake8
- **型チェック**: mypy

```bash
# コードフォーマット
black .

# リンターチェック
flake8 .

# 型チェック
mypy .
```

### コミット前チェック
```bash
# pre-commitフックのセットアップ
pre-commit install

# 手動実行
pre-commit run --all-files
```

## トラブルシューティング

### PostgreSQL接続エラー
```bash
# Dockerコンテナが起動しているか確認
docker ps

# データベースを再起動
docker-compose restart postgres
```

### 依存関係のエラー
```bash
# 依存関係を再インストール
pip install --upgrade -r requirements.txt
```

## ライセンス
MIT License
