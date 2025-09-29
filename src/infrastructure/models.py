"""SQLAlchemy models."""

from datetime import datetime
from typing import Optional
from uuid import uuid4

from sqlalchemy import (
    Boolean,
    Column,
    DateTime,
    Float,
    ForeignKey,
    Integer,
    JSON,
    String,
    Text,
)
from sqlalchemy.dialects.postgresql import UUID
from sqlalchemy.orm import relationship

from src.infrastructure.database import Base


def generate_uuid():
    """Generate UUID for primary keys."""
    return str(uuid4())


class CustomerModel(Base):
    """Customer SQLAlchemy model."""

    __tablename__ = "customers"

    id = Column(String, primary_key=True, default=generate_uuid)
    external_id = Column(String, unique=True, index=True, nullable=False)
    email = Column(String, index=True)
    first_name = Column(String)
    last_name = Column(String)
    registration_date = Column(DateTime)
    last_activity_date = Column(DateTime)
    total_orders = Column(Integer, default=0)
    total_spent = Column(Float, default=0.0)
    segment = Column(String)
    segment_score = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    transactions = relationship("TransactionModel", back_populates="customer")
    rfm_metrics = relationship("RFMModel", back_populates="customer")
    recommendations = relationship("RecommendationModel", back_populates="customer")


class ProductModel(Base):
    """Product SQLAlchemy model."""

    __tablename__ = "products"

    id = Column(String, primary_key=True, default=generate_uuid)
    external_id = Column(String, unique=True, index=True, nullable=False)
    name = Column(String, nullable=False)
    category = Column(String, index=True)
    subcategory = Column(String, index=True)
    price = Column(Float, default=0.0)
    description = Column(Text)
    brand = Column(String, index=True)
    features = Column(JSON)
    is_active = Column(Boolean, default=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    # Relationships
    recommendations = relationship("RecommendationModel", back_populates="product")


class TransactionModel(Base):
    """Transaction SQLAlchemy model."""

    __tablename__ = "transactions"

    id = Column(String, primary_key=True, default=generate_uuid)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False)
    external_transaction_id = Column(String, unique=True, index=True, nullable=False)
    transaction_date = Column(DateTime, nullable=False, index=True)
    total_amount = Column(Float, nullable=False)
    items = Column(JSON)
    payment_method = Column(String)
    status = Column(String, default="completed")
    created_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship("CustomerModel", back_populates="transactions")


class RFMModel(Base):
    """RFM metrics SQLAlchemy model."""

    __tablename__ = "rfm_metrics"

    id = Column(String, primary_key=True, default=generate_uuid)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False)
    recency = Column(Integer, nullable=False)
    frequency = Column(Integer, nullable=False)
    monetary = Column(Float, nullable=False)
    recency_score = Column(Integer, nullable=False)
    frequency_score = Column(Integer, nullable=False)
    monetary_score = Column(Integer, nullable=False)
    rfm_score = Column(String, nullable=False)
    segment = Column(String, nullable=False)
    calculated_at = Column(DateTime, default=datetime.utcnow)

    # Relationships
    customer = relationship("CustomerModel", back_populates="rfm_metrics")


class RecommendationModel(Base):
    """Recommendation SQLAlchemy model."""

    __tablename__ = "recommendations"

    id = Column(String, primary_key=True, default=generate_uuid)
    customer_id = Column(String, ForeignKey("customers.id"), nullable=False)
    product_id = Column(String, ForeignKey("products.id"), nullable=False)
    score = Column(Float, nullable=False)
    reason = Column(String, nullable=False)
    algorithm = Column(String, nullable=False)
    context = Column(JSON)
    created_at = Column(DateTime, default=datetime.utcnow)
    expires_at = Column(DateTime)

    # Relationships
    customer = relationship("CustomerModel", back_populates="recommendations")
    product = relationship("ProductModel", back_populates="recommendations")


class MLModelModel(Base):
    """ML Model SQLAlchemy model."""

    __tablename__ = "ml_models"

    id = Column(String, primary_key=True, default=generate_uuid)
    name = Column(String, nullable=False)
    model_type = Column(String, nullable=False, index=True)
    version = Column(String, nullable=False)
    status = Column(String, nullable=False, index=True)
    accuracy = Column(Float)
    precision = Column(Float)
    recall = Column(Float)
    f1_score = Column(Float)
    training_data_size = Column(Integer)
    features = Column(JSON)
    hyperparameters = Column(JSON)
    model_path = Column(String)
    created_at = Column(DateTime, default=datetime.utcnow)
    trained_at = Column(DateTime)
    deployed_at = Column(DateTime)


class PredictionRequestModel(Base):
    """Prediction request SQLAlchemy model."""

    __tablename__ = "prediction_requests"

    id = Column(String, primary_key=True, default=generate_uuid)
    model_id = Column(String, ForeignKey("ml_models.id"), nullable=False)
    input_data = Column(JSON, nullable=False)
    prediction = Column(JSON)
    confidence = Column(Float)
    processing_time_ms = Column(Float)
    created_at = Column(DateTime, default=datetime.utcnow)
    processed_at = Column(DateTime)