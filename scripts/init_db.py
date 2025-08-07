#!/usr/bin/env python
"""
データベース初期化スクリプト
テーブルの作成と初期データの投入を行う
"""
import sys
import os
from pathlib import Path

# プロジェクトルートをPythonパスに追加
sys.path.insert(0, str(Path(__file__).parent.parent))

from backend.db.database import init_db, drop_all_tables, SessionLocal
from backend.db.models import Politician, CollectionLog
from datetime import datetime


def create_initial_politicians():
    """
    初期の政治家データを投入
    """
    db = SessionLocal()
    
    # サンプル政治家データ（実際のデータに置き換える必要あり）
    politicians_data = [
        {
            "name": "岸田文雄",
            "party": "自由民主党",
            "x_username": "kishida230",
            "diet_member_id": "kishida_fumio",
            "description": "第100・101代内閣総理大臣"
        },
        {
            "name": "立憲民主党議員A",
            "party": "立憲民主党",
            "x_username": None,  # 後で実際のユーザー名を設定
            "diet_member_id": "sample_id_1",
            "description": "立憲民主党所属議員"
        },
        {
            "name": "日本維新の会議員A",
            "party": "日本維新の会",
            "x_username": None,
            "diet_member_id": "sample_id_2",
            "description": "日本維新の会所属議員"
        },
        # 実際には9名分のデータを用意
    ]
    
    try:
        for data in politicians_data:
            # 既存チェック
            existing = db.query(Politician).filter(
                Politician.name == data["name"]
            ).first()
            
            if not existing:
                politician = Politician(**data)
                db.add(politician)
                print(f"政治家を追加: {data['name']}")
            else:
                print(f"既に存在: {data['name']}")
        
        db.commit()
        print("初期データの投入が完了しました")
        
    except Exception as e:
        db.rollback()
        print(f"エラーが発生しました: {e}")
    finally:
        db.close()


def main():
    """
    メイン処理
    """
    print("=" * 50)
    print("データベース初期化スクリプト")
    print("=" * 50)
    
    # 環境確認
    env = os.getenv("PYTHON_ENV", "development")
    print(f"環境: {env}")
    
    if env == "production":
        response = input("本番環境です。続行しますか？ (yes/no): ")
        if response.lower() != "yes":
            print("処理を中止しました")
            return
    
    # オプション選択
    print("\n実行する処理を選択してください:")
    print("1. テーブルの作成のみ")
    print("2. テーブルの作成と初期データ投入")
    print("3. 全テーブル削除後、再作成と初期データ投入（開発環境のみ）")
    
    choice = input("\n選択 (1-3): ")
    
    if choice == "1":
        print("\nテーブルを作成中...")
        init_db()
        
    elif choice == "2":
        print("\nテーブルを作成中...")
        init_db()
        print("\n初期データを投入中...")
        create_initial_politicians()
        
    elif choice == "3":
        if env == "production":
            print("本番環境では実行できません")
            return
            
        print("\n既存テーブルを削除中...")
        drop_all_tables()
        print("\nテーブルを作成中...")
        init_db()
        print("\n初期データを投入中...")
        create_initial_politicians()
        
    else:
        print("無効な選択です")
        return
    
    print("\n処理が完了しました")


if __name__ == "__main__":
    main()
