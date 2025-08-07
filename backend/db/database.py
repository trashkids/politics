"""
データベース接続管理
"""
import os
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker, Session
from sqlalchemy.pool import NullPool
from typing import Generator
from dotenv import load_dotenv

# 環境変数の読み込み
load_dotenv()

# データベース接続URL
DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql://postgres:password@localhost:5432/politics_dev"
)

# 本番環境では接続プールを使用
if os.getenv("PYTHON_ENV") == "production":
    engine = create_engine(
        DATABASE_URL,
        pool_size=20,
        max_overflow=40,
        pool_pre_ping=True,
        echo=False
    )
else:
    # 開発環境では接続プールを無効化（デバッグしやすくするため）
    engine = create_engine(
        DATABASE_URL,
        poolclass=NullPool,
        echo=True  # SQLログを出力
    )

# セッションファクトリーの作成
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)


def get_db() -> Generator[Session, None, None]:
    """
    データベースセッションを取得する依存性注入用関数
    FastAPIのDependsで使用
    """
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


def init_db():
    """
    データベースの初期化
    テーブルが存在しない場合は作成する
    """
    from backend.db.models import Base
    Base.metadata.create_all(bind=engine)
    print("データベーステーブルを作成しました")


def drop_all_tables():
    """
    全てのテーブルを削除（開発用）
    本番環境では使用しないこと
    """
    from backend.db.models import Base
    if os.getenv("PYTHON_ENV") != "production":
        Base.metadata.drop_all(bind=engine)
        print("全てのテーブルを削除しました")
    else:
        print("本番環境ではテーブルの削除はできません")
