"""
政治家発言追跡システム - メインAPIエントリーポイント
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
import os
from dotenv import load_dotenv

# 環境変数の読み込み
load_dotenv()

# アプリケーションのライフサイクル管理
@asynccontextmanager
async def lifespan(app: FastAPI):
    """
    アプリケーションの起動・終了時の処理
    """
    # 起動時の処理
    print("🚀 政治家発言追跡システム APIサーバー起動中...")
    yield
    # 終了時の処理
    print("👋 APIサーバー終了")

# FastAPIアプリケーションの初期化
app = FastAPI(
    title="政治家発言追跡システム API",
    description="政治家の発言の一貫性を追跡・可視化するためのAPI",
    version="0.1.0",
    lifespan=lifespan,
)

# CORS設定
origins = os.getenv("CORS_ORIGINS", "http://localhost:3000").split(",")

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ルートエンドポイント
@app.get("/")
async def root():
    """
    APIのルートエンドポイント
    """
    return {
        "message": "政治家発言追跡システム API",
        "version": "0.1.0",
        "status": "operational"
    }

# ヘルスチェックエンドポイント
@app.get("/health")
async def health_check():
    """
    ヘルスチェック用エンドポイント
    """
    return {
        "status": "healthy",
        "service": "politics-tracker-api",
        "timestamp": "2025-08-07T16:35:00+09:00"
    }

# API情報エンドポイント
@app.get("/api/info")
async def api_info():
    """
    API情報を返すエンドポイント
    """
    return {
        "name": "政治家発言追跡システム API",
        "version": "0.1.0",
        "endpoints": {
            "public": [
                "/api/politicians",
                "/api/politicians/{id}",
                "/api/politicians/{id}/timeline",
                "/api/politicians/{id}/consistency",
                "/api/search"
            ],
            "internal": [
                "/internal/collect/x",
                "/internal/collect/diet",
                "/internal/analyze"
            ]
        },
        "documentation": "/docs",
        "openapi": "/openapi.json"
    }
