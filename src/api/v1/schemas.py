"""Pydantic models for API requests and responses."""

from datetime import datetime
from typing import Dict, List, Optional
from uuid import UUID

from pydantic import BaseModel, Field, validator


# Base models
class BaseResponse(BaseModel):
    """Base response model."""
    
    success: bool = True
    message: Optional[str] = None
    timestamp: datetime = Field(default_factory=datetime.utcnow)


class ErrorResponse(BaseResponse):
    """Error response model."""
    
    success: bool = False
    error_code: Optional[str] = None
    details: Optional[Dict] = None


# Customer models
class CustomerBase(BaseModel):
    """Base customer model."""
    
    external_id: str = Field(..., description="External customer ID")
    email: Optional[str] = Field(None, description="Customer email")
    first_name: Optional[str] = Field(None, description="Customer first name")
    last_name: Optional[str] = Field(None, description="Customer last name")


class CustomerCreate(CustomerBase):
    """Customer creation model."""
    
    registration_date: Optional[datetime] = None


class CustomerResponse(CustomerBase):
    """Customer response model."""
    
    id: UUID
    total_orders: int = 0
    total_spent: float = 0.0
    segment: Optional[str] = None
    segment_score: Optional[float] = None
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Product models
class ProductBase(BaseModel):
    """Base product model."""
    
    external_id: str = Field(..., description="External product ID")
    name: str = Field(..., description="Product name")
    category: Optional[str] = Field(None, description="Product category")
    subcategory: Optional[str] = Field(None, description="Product subcategory")
    price: float = Field(0.0, ge=0, description="Product price")
    description: Optional[str] = Field(None, description="Product description")
    brand: Optional[str] = Field(None, description="Product brand")


class ProductCreate(ProductBase):
    """Product creation model."""
    
    features: Optional[Dict] = Field(None, description="Product features")
    is_active: bool = True


class ProductResponse(ProductBase):
    """Product response model."""
    
    id: UUID
    features: Optional[Dict] = None
    is_active: bool = True
    created_at: datetime
    updated_at: datetime

    class Config:
        from_attributes = True


# Transaction models
class TransactionItem(BaseModel):
    """Transaction item model."""
    
    product_id: str = Field(..., description="Product ID")
    product_name: Optional[str] = Field(None, description="Product name")
    quantity: int = Field(1, ge=1, description="Item quantity")
    unit_price: float = Field(..., ge=0, description="Unit price")
    total_price: float = Field(..., ge=0, description="Total price for this item")


class TransactionCreate(BaseModel):
    """Transaction creation model."""
    
    customer_external_id: str = Field(..., description="Customer external ID")
    external_transaction_id: str = Field(..., description="External transaction ID")
    transaction_date: datetime = Field(..., description="Transaction date")
    total_amount: float = Field(..., ge=0, description="Total transaction amount")
    items: List[TransactionItem] = Field(..., description="Transaction items")
    payment_method: Optional[str] = Field(None, description="Payment method")


class TransactionResponse(BaseModel):
    """Transaction response model."""
    
    id: UUID
    customer_id: UUID
    external_transaction_id: str
    transaction_date: datetime
    total_amount: float
    items: List[Dict]
    payment_method: Optional[str]
    status: str
    created_at: datetime

    class Config:
        from_attributes = True


# RFM models
class RFMMetricsResponse(BaseModel):
    """RFM metrics response model."""
    
    customer_id: UUID
    recency: int = Field(..., description="Days since last purchase")
    frequency: int = Field(..., description="Number of transactions")
    monetary: float = Field(..., description="Total amount spent")
    recency_score: int = Field(..., ge=1, le=5, description="Recency score (1-5)")
    frequency_score: int = Field(..., ge=1, le=5, description="Frequency score (1-5)")
    monetary_score: int = Field(..., ge=1, le=5, description="Monetary score (1-5)")
    rfm_score: str = Field(..., description="Combined RFM score")
    segment: str = Field(..., description="Customer segment")
    calculated_at: datetime

    class Config:
        from_attributes = True


class SegmentationRequest(BaseModel):
    """Customer segmentation request."""
    
    customer_ids: Optional[List[str]] = Field(None, description="Specific customer IDs to segment")
    force_recalculate: bool = Field(False, description="Force recalculation of RFM metrics")


class SegmentationResponse(BaseResponse):
    """Customer segmentation response."""
    
    segments_updated: int = Field(..., description="Number of customer segments updated")
    segments: Dict[str, int] = Field(..., description="Segment distribution")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")


# Recommendation models
class RecommendationResponse(BaseModel):
    """Product recommendation response."""
    
    id: UUID
    product_id: UUID
    product_name: Optional[str] = None
    product_category: Optional[str] = None
    score: float = Field(..., ge=0, le=1, description="Recommendation score")
    reason: str = Field(..., description="Recommendation reason")
    algorithm: str = Field(..., description="Algorithm used")
    context: Optional[Dict] = Field(None, description="Additional context")

    class Config:
        from_attributes = True


class RecommendationRequest(BaseModel):
    """Recommendation generation request."""
    
    customer_id: str = Field(..., description="Customer ID")
    num_recommendations: int = Field(10, ge=1, le=50, description="Number of recommendations")
    algorithms: Optional[List[str]] = Field(
        None,
        description="Algorithms to use (collaborative, content_based, popularity)"
    )
    
    @validator('algorithms')
    def validate_algorithms(cls, v):
        if v is not None:
            valid_algorithms = {'collaborative', 'content_based', 'popularity'}
            for algo in v:
                if algo not in valid_algorithms:
                    raise ValueError(f"Invalid algorithm: {algo}")
        return v


class BatchRecommendationRequest(BaseModel):
    """Batch recommendation request."""
    
    customer_ids: List[str] = Field(..., description="List of customer IDs")
    num_recommendations: int = Field(10, ge=1, le=50, description="Number of recommendations per customer")
    algorithms: Optional[List[str]] = Field(None, description="Algorithms to use")


class BatchRecommendationResponse(BaseResponse):
    """Batch recommendation response."""
    
    total_customers: int = Field(..., description="Total customers processed")
    successful_customers: int = Field(..., description="Successfully processed customers")
    failed_customers: int = Field(..., description="Failed customer processes")
    total_recommendations: int = Field(..., description="Total recommendations generated")
    processing_time_ms: float = Field(..., description="Processing time in milliseconds")


# Model management models
class ModelMetrics(BaseModel):
    """Model performance metrics."""
    
    accuracy: Optional[float] = Field(None, ge=0, le=1)
    precision: Optional[float] = Field(None, ge=0, le=1)
    recall: Optional[float] = Field(None, ge=0, le=1)
    f1_score: Optional[float] = Field(None, ge=0, le=1)


class ModelResponse(BaseModel):
    """ML model response."""
    
    id: UUID
    name: str
    model_type: str
    version: str
    status: str
    metrics: Optional[ModelMetrics] = None
    training_data_size: Optional[int] = None
    features: Optional[List[str]] = None
    created_at: datetime
    trained_at: Optional[datetime] = None
    deployed_at: Optional[datetime] = None

    class Config:
        from_attributes = True


class ModelTrainingRequest(BaseModel):
    """Model training request."""
    
    model_type: str = Field(..., description="Type of model to train")
    model_name: Optional[str] = Field(None, description="Custom model name")
    hyperparameters: Optional[Dict] = Field(None, description="Model hyperparameters")
    force_retrain: bool = Field(False, description="Force retraining even if current model is good")


class ModelTrainingResponse(BaseResponse):
    """Model training response."""
    
    model_id: UUID = Field(..., description="ID of the trained model")
    training_time_ms: float = Field(..., description="Training time in milliseconds")
    metrics: Optional[ModelMetrics] = None


# Data management models
class DataUploadRequest(BaseModel):
    """Data upload request."""
    
    data_type: str = Field(..., description="Type of data (customers, products, transactions)")
    file_format: str = Field("csv", description="File format")
    has_header: bool = Field(True, description="Whether file has header row")


class DataStatsResponse(BaseResponse):
    """Data statistics response."""
    
    customers_count: int = Field(..., description="Total number of customers")
    products_count: int = Field(..., description="Total number of products")
    transactions_count: int = Field(..., description="Total number of transactions")
    date_range: Optional[Dict[str, datetime]] = Field(None, description="Transaction date range")
    segments_distribution: Optional[Dict[str, int]] = Field(None, description="Customer segment distribution")


# Health and monitoring models
class HealthResponse(BaseModel):
    """Health check response."""
    
    status: str = Field(..., description="Service status")
    version: str = Field(..., description="Application version")
    environment: str = Field(..., description="Environment")
    database_status: str = Field(..., description="Database connection status")
    cache_status: str = Field(..., description="Cache connection status")
    model_status: Dict[str, str] = Field(..., description="ML models status")
    uptime_seconds: float = Field(..., description="Service uptime in seconds")