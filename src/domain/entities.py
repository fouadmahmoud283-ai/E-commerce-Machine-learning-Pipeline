"""Domain entities."""

from dataclasses import dataclass
from datetime import datetime
from enum import Enum
from typing import Dict, List, Optional
from uuid import UUID, uuid4


class CustomerSegment(str, Enum):
    """Customer segment types."""
    
    CHAMPIONS = "Champions"
    LOYAL_CUSTOMERS = "Loyal Customers"
    POTENTIAL_LOYALISTS = "Potential Loyalists"
    NEW_CUSTOMERS = "New Customers"
    PROMISING = "Promising"
    NEED_ATTENTION = "Need Attention"
    ABOUT_TO_SLEEP = "About To Sleep"
    AT_RISK = "At Risk"
    CANNOT_LOSE_THEM = "Cannot Lose Them"
    HIBERNATING = "Hibernating"
    LOST = "Lost"


class ModelType(str, Enum):
    """ML model types."""
    
    SEGMENTATION = "segmentation"
    RECOMMENDATION = "recommendation"
    CHURN_PREDICTION = "churn_prediction"


class ModelStatus(str, Enum):
    """Model training/deployment status."""
    
    TRAINING = "training"
    TRAINED = "trained"
    DEPLOYED = "deployed"
    FAILED = "failed"
    DEPRECATED = "deprecated"


@dataclass
class Customer:
    """Customer entity."""
    
    id: UUID
    external_id: str
    email: Optional[str] = None
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    registration_date: Optional[datetime] = None
    last_activity_date: Optional[datetime] = None
    total_orders: int = 0
    total_spent: float = 0.0
    segment: Optional[CustomerSegment] = None
    segment_score: Optional[float] = None
    created_at: datetime = None
    updated_at: datetime = None

    def __post_init__(self):
        if self.id is None:
            self.id = uuid4()
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()


@dataclass
class Product:
    """Product entity."""
    
    id: UUID
    external_id: str
    name: str
    category: Optional[str] = None
    subcategory: Optional[str] = None
    price: float = 0.0
    description: Optional[str] = None
    brand: Optional[str] = None
    features: Optional[Dict] = None
    is_active: bool = True
    created_at: datetime = None
    updated_at: datetime = None

    def __post_init__(self):
        if self.id is None:
            self.id = uuid4()
        if self.created_at is None:
            self.created_at = datetime.utcnow()
        if self.updated_at is None:
            self.updated_at = datetime.utcnow()


@dataclass
class Transaction:
    """Transaction entity."""
    
    id: UUID
    customer_id: UUID
    external_transaction_id: str
    transaction_date: datetime
    total_amount: float
    items: List[Dict] = None
    payment_method: Optional[str] = None
    status: str = "completed"
    created_at: datetime = None

    def __post_init__(self):
        if self.id is None:
            self.id = uuid4()
        if self.items is None:
            self.items = []
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class RFMMetrics:
    """RFM analysis metrics."""
    
    customer_id: UUID
    recency: int  # Days since last purchase
    frequency: int  # Number of transactions
    monetary: float  # Total spent
    recency_score: int  # 1-5 scale
    frequency_score: int  # 1-5 scale
    monetary_score: int  # 1-5 scale
    rfm_score: str  # Combined score (e.g., "555")
    segment: CustomerSegment
    calculated_at: datetime = None

    def __post_init__(self):
        if self.calculated_at is None:
            self.calculated_at = datetime.utcnow()


@dataclass
class Recommendation:
    """Product recommendation entity."""
    
    id: UUID
    customer_id: UUID
    product_id: UUID
    score: float
    reason: str  # Why this product was recommended
    algorithm: str  # Which algorithm generated this
    context: Optional[Dict] = None
    created_at: datetime = None
    expires_at: Optional[datetime] = None

    def __post_init__(self):
        if self.id is None:
            self.id = uuid4()
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class MLModel:
    """ML Model entity."""
    
    id: UUID
    name: str
    model_type: ModelType
    version: str
    status: ModelStatus
    accuracy: Optional[float] = None
    precision: Optional[float] = None
    recall: Optional[float] = None
    f1_score: Optional[float] = None
    training_data_size: Optional[int] = None
    features: Optional[List[str]] = None
    hyperparameters: Optional[Dict] = None
    model_path: Optional[str] = None
    created_at: datetime = None
    trained_at: Optional[datetime] = None
    deployed_at: Optional[datetime] = None

    def __post_init__(self):
        if self.id is None:
            self.id = uuid4()
        if self.created_at is None:
            self.created_at = datetime.utcnow()


@dataclass
class PredictionRequest:
    """Prediction request entity."""
    
    id: UUID
    model_id: UUID
    input_data: Dict
    prediction: Optional[Dict] = None
    confidence: Optional[float] = None
    processing_time_ms: Optional[float] = None
    created_at: datetime = None
    processed_at: Optional[datetime] = None

    def __post_init__(self):
        if self.id is None:
            self.id = uuid4()
        if self.created_at is None:
            self.created_at = datetime.utcnow()