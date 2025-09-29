"""Customer endpoints."""

import time
from typing import List, Optional
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.api.v1.schemas import (
    CustomerCreate,
    CustomerResponse,
    RFMMetricsResponse,
    SegmentationRequest,
    SegmentationResponse,
)
from src.application.segmentation_service import CustomerSegmentationService
from src.infrastructure.database import get_db
from src.infrastructure.repositories.customer_repository import SQLCustomerRepository
from src.infrastructure.repositories.rfm_repository import SQLRFMRepository
from src.infrastructure.repositories.transaction_repository import SQLTransactionRepository

router = APIRouter()


def get_segmentation_service(db: Session = Depends(get_db)) -> CustomerSegmentationService:
    """Get customer segmentation service."""
    customer_repo = SQLCustomerRepository(db)
    transaction_repo = SQLTransactionRepository(db)
    rfm_repo = SQLRFMRepository(db)
    return CustomerSegmentationService(customer_repo, transaction_repo, rfm_repo)


@router.get("/", response_model=List[CustomerResponse])
async def list_customers(
    limit: int = 100,
    offset: int = 0,
    db: Session = Depends(get_db),
) -> List[CustomerResponse]:
    """List all customers with pagination."""
    customer_repo = SQLCustomerRepository(db)
    customers = await customer_repo.list_all(limit=limit, offset=offset)
    return [CustomerResponse.from_orm(customer) for customer in customers]


@router.get("/{customer_id}", response_model=CustomerResponse)
async def get_customer(
    customer_id: UUID,
    db: Session = Depends(get_db),
) -> CustomerResponse:
    """Get customer by ID."""
    customer_repo = SQLCustomerRepository(db)
    customer = await customer_repo.get_by_id(customer_id)
    
    if not customer:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Customer not found"
        )
    
    return CustomerResponse.from_orm(customer)


@router.get("/{customer_id}/rfm", response_model=RFMMetricsResponse)
async def get_customer_rfm_metrics(
    customer_id: UUID,
    recalculate: bool = False,
    segmentation_service: CustomerSegmentationService = Depends(get_segmentation_service),
) -> RFMMetricsResponse:
    """Get RFM metrics for a customer."""
    try:
        if recalculate:
            rfm_metrics = await segmentation_service.calculate_rfm_metrics(customer_id)
            await segmentation_service.rfm_repo.create_or_update(rfm_metrics)
        else:
            rfm_metrics = await segmentation_service.rfm_repo.get_by_customer(customer_id)
            
            if not rfm_metrics:
                # Calculate if not exists
                rfm_metrics = await segmentation_service.calculate_rfm_metrics(customer_id)
                await segmentation_service.rfm_repo.create_or_update(rfm_metrics)
        
        return RFMMetricsResponse(
            customer_id=rfm_metrics.customer_id,
            recency=rfm_metrics.recency,
            frequency=rfm_metrics.frequency,
            monetary=rfm_metrics.monetary,
            recency_score=rfm_metrics.recency_score,
            frequency_score=rfm_metrics.frequency_score,
            monetary_score=rfm_metrics.monetary_score,
            rfm_score=rfm_metrics.rfm_score,
            segment=rfm_metrics.segment.value,
            calculated_at=rfm_metrics.calculated_at,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error calculating RFM metrics: {str(e)}"
        )


@router.post("/segment", response_model=SegmentationResponse)
async def segment_customers(
    request: SegmentationRequest,
    segmentation_service: CustomerSegmentationService = Depends(get_segmentation_service),
) -> SegmentationResponse:
    """Segment customers using RFM analysis."""
    start_time = time.time()
    
    try:
        if request.customer_ids:
            # Segment specific customers
            rfm_metrics = []
            for customer_id_str in request.customer_ids:
                try:
                    customer_id = UUID(customer_id_str)
                    metrics = await segmentation_service.calculate_rfm_metrics(customer_id)
                    rfm_metrics.append(metrics)
                except ValueError:
                    continue  # Skip invalid UUIDs
            
            if rfm_metrics:
                await segmentation_service.rfm_repo.bulk_create_or_update(rfm_metrics)
        else:
            # Segment all customers
            rfm_metrics = await segmentation_service.batch_calculate_rfm()
        
        # Calculate segment distribution
        segments = {}
        for metrics in rfm_metrics:
            segment = metrics.segment.value
            segments[segment] = segments.get(segment, 0) + 1
        
        processing_time = (time.time() - start_time) * 1000
        
        return SegmentationResponse(
            message="Customer segmentation completed successfully",
            segments_updated=len(rfm_metrics),
            segments=segments,
            processing_time_ms=processing_time,
        )
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error during customer segmentation: {str(e)}"
        )


@router.get("/{customer_id}/segment", response_model=str)
async def get_customer_segment(
    customer_id: UUID,
    segmentation_service: CustomerSegmentationService = Depends(get_segmentation_service),
) -> str:
    """Get customer segment."""
    try:
        rfm_metrics = await segmentation_service.rfm_repo.get_by_customer(customer_id)
        
        if not rfm_metrics:
            # Calculate if not exists
            rfm_metrics = await segmentation_service.calculate_rfm_metrics(customer_id)
            await segmentation_service.rfm_repo.create_or_update(rfm_metrics)
        
        return rfm_metrics.segment.value
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting customer segment: {str(e)}"
        )