#!/bin/bash

# 開発サーバー起動スクリプト

echo "🚀 政治家発言追跡システム - バックエンド開発サーバー起動"

# 仮想環境の有効化
if [ -d "venv" ]; then
    echo "✅ 仮想環境を有効化中..."
    source venv/bin/activate
else
    echo "⚠️  仮想環境が見つかりません。作成中..."
    python3 -m venv venv
    source venv/bin/activate
    echo "📦 依存関係をインストール中..."
    pip install --upgrade pip
    pip install -r requirements.txt
fi

# 環境変数の読み込み
if [ -f ".env.development" ]; then
    echo "✅ 開発環境の設定を読み込み中..."
    export $(cat .env.development | grep -v '^#' | xargs)
fi

# ログディレクトリの作成
if [ ! -d "logs" ]; then
    echo "📁 ログディレクトリを作成中..."
    mkdir -p logs
fi

# FastAPIサーバーの起動
echo "🎯 FastAPIサーバーを起動中..."
echo "📌 URL: http://localhost:8000"
echo "📚 API Docs: http://localhost:8000/docs"
echo "📊 OpenAPI: http://localhost:8000/openapi.json"
echo ""
echo "停止するには Ctrl+C を押してください"
echo "========================================="

uvicorn api.main:app --host 0.0.0.0 --port 8000 --reload
