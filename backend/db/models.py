"""
データベースモデル定義
SQLAlchemy ORMモデル
"""
from datetime import datetime
from typing import Optional, Dict, Any
from sqlalchemy import (
    Column, Integer, String, Text, Float, DateTime, 
    ForeignKey, Index, JSON, Boolean, UniqueConstraint
)
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import relationship

Base = declarative_base()


class Politician(Base):
    """政治家マスタテーブル"""
    __tablename__ = "politicians"
    
    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(100), nullable=False, index=True)
    party = Column(String(100))
    x_username = Column(String(50), unique=True, index=True)
    diet_member_id = Column(String(50), unique=True, index=True)
    profile_image_url = Column(String(500))
    description = Column(Text)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # リレーション
    x_posts = relationship("XPost", back_populates="politician", cascade="all, delete-orphan")
    diet_speeches = relationship("DietSpeech", back_populates="politician", cascade="all, delete-orphan")
    consistency_analyses = relationship("ConsistencyAnalysis", back_populates="politician", cascade="all, delete-orphan")
    
    def __repr__(self):
        return f"<Politician(id={self.id}, name='{self.name}', party='{self.party}')>"


class XPost(Base):
    """X（Twitter）投稿テーブル"""
    __tablename__ = "x_posts"
    
    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    post_id = Column(String(100), unique=True, nullable=False, index=True)
    content = Column(Text, nullable=False)
    posted_at = Column(DateTime, nullable=False, index=True)
    retweet_count = Column(Integer, default=0)
    like_count = Column(Integer, default=0)
    reply_count = Column(Integer, default=0)
    quote_count = Column(Integer, default=0)
    is_retweet = Column(Boolean, default=False)
    is_deleted = Column(Boolean, default=False)
    raw_data = Column(JSON)  # 元データを保存
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # リレーション
    politician = relationship("Politician", back_populates="x_posts")
    
    # インデックス
    __table_args__ = (
        Index("idx_x_posts_politician_posted", "politician_id", "posted_at"),
    )
    
    def __repr__(self):
        return f"<XPost(id={self.id}, politician_id={self.politician_id}, posted_at='{self.posted_at}')>"


class DietSpeech(Base):
    """国会発言テーブル"""
    __tablename__ = "diet_speeches"
    
    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    session_id = Column(String(100), nullable=False, index=True)
    meeting_name = Column(String(200))  # 会議名
    issue_number = Column(String(50))   # 号数
    content = Column(Text, nullable=False)
    spoke_at = Column(DateTime, nullable=False, index=True)
    committee_name = Column(String(200))
    speech_order = Column(Integer)  # 発言順序
    speech_url = Column(String(500))  # 議事録URL
    raw_data = Column(JSON)  # 元データを保存
    created_at = Column(DateTime, default=datetime.utcnow)
    
    # リレーション
    politician = relationship("Politician", back_populates="diet_speeches")
    
    # インデックス
    __table_args__ = (
        Index("idx_diet_speeches_politician_spoke", "politician_id", "spoke_at"),
        UniqueConstraint("session_id", "politician_id", "speech_order", name="uq_diet_speech"),
    )
    
    def __repr__(self):
        return f"<DietSpeech(id={self.id}, politician_id={self.politician_id}, spoke_at='{self.spoke_at}')>"


class ConsistencyAnalysis(Base):
    """一貫性分析結果テーブル"""
    __tablename__ = "consistency_analyses"
    
    id = Column(Integer, primary_key=True, index=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False, index=True)
    topic = Column(String(200), nullable=False, index=True)
    topic_category = Column(String(100))  # トピックカテゴリ（経済、外交、社会保障等）
    x_stance = Column(Text)  # X上での立場
    diet_stance = Column(Text)  # 国会での立場
    consistency_score = Column(Float, nullable=False, index=True)  # 0-100のスコア
    confidence_level = Column(Float)  # 分析の確信度
    
    # 分析詳細（JSON形式）
    analysis_details = Column(JSON)
    """
    analysis_details の構造例:
    {
        "x_posts_analyzed": [post_ids],
        "diet_speeches_analyzed": [speech_ids],
        "contradictions": [
            {
                "x_statement": "...",
                "diet_statement": "...",
                "contradiction_type": "direct|partial|context",
                "severity": "high|medium|low"
            }
        ],
        "supporting_evidence": [...],
        "llm_reasoning": "...",
        "tokens_used": 1234
    }
    """
    
    # 分析メタデータ
    analysis_version = Column(String(20))  # 分析アルゴリズムのバージョン
    analyzed_at = Column(DateTime, default=datetime.utcnow, index=True)
    is_verified = Column(Boolean, default=False)  # 人間による検証済みフラグ
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # リレーション
    politician = relationship("Politician", back_populates="consistency_analyses")
    
    # インデックス
    __table_args__ = (
        Index("idx_consistency_politician_topic", "politician_id", "topic"),
        Index("idx_consistency_score", "consistency_score"),
        Index("idx_consistency_analyzed", "analyzed_at"),
    )
    
    def __repr__(self):
        return f"<ConsistencyAnalysis(id={self.id}, politician_id={self.politician_id}, topic='{self.topic}', score={self.consistency_score})>"


# 追加のモデル（将来の拡張用）

class CollectionLog(Base):
    """データ収集ログテーブル"""
    __tablename__ = "collection_logs"
    
    id = Column(Integer, primary_key=True)
    source = Column(String(50), nullable=False)  # "x" or "diet"
    status = Column(String(20), nullable=False)  # "success", "partial", "failed"
    started_at = Column(DateTime, nullable=False)
    completed_at = Column(DateTime)
    records_collected = Column(Integer, default=0)
    error_message = Column(Text)
    details = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index("idx_collection_log_source_started", "source", "started_at"),
    )


class AnalysisQueue(Base):
    """分析待ちキューテーブル"""
    __tablename__ = "analysis_queue"
    
    id = Column(Integer, primary_key=True)
    politician_id = Column(Integer, ForeignKey("politicians.id"), nullable=False)
    topic = Column(String(200))
    priority = Column(Integer, default=0)  # 優先度（高いほど優先）
    status = Column(String(20), default="pending")  # "pending", "processing", "completed", "failed"
    scheduled_at = Column(DateTime)
    started_at = Column(DateTime)
    completed_at = Column(DateTime)
    error_message = Column(Text)
    created_at = Column(DateTime, default=datetime.utcnow)
    
    __table_args__ = (
        Index("idx_queue_status_priority", "status", "priority"),
    )
