import os
import requests
from datetime import datetime, timedelta
from typing import List, Dict, Any, Optional
from backend.db.database import SessionLocal
from backend.db import models
import logging
import time

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

def parse_datetime(dt_str: str) -> Optional[datetime]:
    """
    国会議事録APIの日付時刻文字列をdatetimeに変換
    """
    if not dt_str:
        return None
    try:
        return datetime.strptime(dt_str, "%Y-%m-%dT%H:%M:%S")
    except ValueError:
        try:
            return datetime.strptime(dt_str, "%Y-%m-%d")
        except ValueError:
            logger.warning(f"Invalid date format: {dt_str}")
            return None

class DietAPIClient:
    BASE_URL = "https://kokkai.ndl.go.jp/api/meeting"

    def __init__(self, api_key: Optional[str] = None):
        self.api_key = api_key or os.getenv("DIET_API_KEY")

    def fetch_speeches(self, start_date: datetime, end_date: datetime, member_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """
        国会議事録APIから発言データを取得
        """
        # 国会図書館 APIはパラメータ形式が異なるため修正
        params = {
            "from": start_date.strftime("%Y-%m-%d"),
            "until": end_date.strftime("%Y-%m-%d"),
            "recordPacking": "json"
        }
        if member_id:
            params["speaker"] = member_id
        if self.api_key:
            params["key"] = self.api_key

        logger.info(f"Fetching Diet speeches from {params['from']} to {params['until']} for member {member_id}")
        resp = requests.get(self.BASE_URL, params=params)
        resp.raise_for_status()
        data = resp.json()
        return data.get("meetingRecord", [])

def save_speeches_to_db(speeches: List[Dict[str, Any]]):
    """
    発言データをDBへ保存（既存はスキップ）
    """
    db = SessionLocal()
    inserted = 0
    try:
        for speech in speeches:
            member_id = speech.get("speakerId")
            politician = db.query(models.Politician).filter(models.Politician.diet_member_id == member_id).first()
            if not politician:
                continue

            exists = db.query(models.DietSpeech).filter_by(
                session_id=speech.get("session"),
                politician_id=politician.id,
                spoke_at=parse_datetime(speech.get("speechDateTime"))
            ).first()
            if exists:
                continue

            record = models.DietSpeech(
                politician_id=politician.id,
                session_id=speech.get("session"),
                content=speech.get("speech"),
                spoke_at=parse_datetime(speech.get("speechDateTime")),
                committee_name=speech.get("meetingName")
            )
            db.add(record)
            inserted += 1

        db.commit()
        logger.info(f"Inserted {inserted} new speeches")
    except Exception as e:
        logger.exception("Error saving speeches to DB")
        db.rollback()
    finally:
        db.close()

import argparse

def collect_daily_speeches(target_date: Optional[datetime] = None):
    """
    指定日の発言を収集（デフォルトは前日）
    """
    client = DietAPIClient()
    if target_date is None:
        target_date = datetime.now() - timedelta(days=1)
    speeches = client.fetch_speeches(target_date, target_date)
    save_speeches_to_db(speeches)

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Collect Diet speeches")
    parser.add_argument("--date", type=str, help="収集対象日 (YYYY-MM-DD)")
    args = parser.parse_args()

    if args.date:
        try:
            target_date = datetime.strptime(args.date, "%Y-%m-%d")
        except ValueError:
            logger.error("Invalid date format. Use YYYY-MM-DD.")
            exit(1)
    else:
        target_date = None

    start = time.time()
    collect_daily_speeches(target_date)
    end = time.time()
    logger.info(f"Collection finished in {end - start:.2f} seconds")
