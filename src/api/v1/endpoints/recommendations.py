"""Recommendation endpoints."""

import time
from typing import List
from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.orm import Session

from src.api.v1.schemas import (
    BatchRecommendationRequest,
    BatchRecommendationResponse,
    RecommendationRequest,
    RecommendationResponse,
)
from src.application.recommendation_service import RecommendationService
from src.infrastructure.database import get_db

router = APIRouter()


def get_recommendation_service(db: Session = Depends(get_db)) -> RecommendationService:
    """Get recommendation service."""
    # This will be implemented when we create the repository implementations
    pass


@router.get("/{customer_id}", response_model=List[RecommendationResponse])
async def get_recommendations(
    customer_id: UUID,
    limit: int = 10,
    recommendation_service: RecommendationService = Depends(get_recommendation_service),
) -> List[RecommendationResponse]:
    """Get product recommendations for a customer."""
    try:
        recommendations = await recommendation_service.get_customer_recommendations(
            customer_id, limit
        )
        
        return [
            RecommendationResponse(
                id=rec.id,
                product_id=rec.product_id,
                score=rec.score,
                reason=rec.reason,
                algorithm=rec.algorithm,
                context=rec.context,
            )
            for rec in recommendations
        ]
    
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error getting recommendations: {str(e)}"
        )


@router.post("/generate", response_model=List[RecommendationResponse])
async def generate_recommendations(
    request: RecommendationRequest,
    recommendation_service: RecommendationService = Depends(get_recommendation_service),
) -> List[RecommendationResponse]:
    """Generate new recommendations for a customer."""
    try:
        customer_id = UUID(request.customer_id)
        recommendations = await recommendation_service.generate_recommendations(
            customer_id=customer_id,
            num_recommendations=request.num_recommendations,
            algorithms=request.algorithms,
        )
        
        return [
            RecommendationResponse(
                id=rec.id,
                product_id=rec.product_id,
                score=rec.score,
                reason=rec.reason,
                algorithm=rec.algorithm,
                context=rec.context,
            )
            for rec in recommendations
        ]
    
    except ValueError as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Invalid customer ID: {str(e)}"
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error generating recommendations: {str(e)}"
        )


@router.post("/batch", response_model=BatchRecommendationResponse)
async def batch_generate_recommendations(
    request: BatchRecommendationRequest,
    recommendation_service: RecommendationService = Depends(get_recommendation_service),
) -> BatchRecommendationResponse:
    """Generate recommendations for multiple customers."""
    start_time = time.time()
    
    total_customers = len(request.customer_ids)
    successful_customers = 0
    failed_customers = 0
    total_recommendations = 0
    
    for customer_id_str in request.customer_ids:
        try:
            customer_id = UUID(customer_id_str)
            recommendations = await recommendation_service.generate_recommendations(
                customer_id=customer_id,
                num_recommendations=request.num_recommendations,
                algorithms=request.algorithms,
            )
            successful_customers += 1
            total_recommendations += len(recommendations)
        
        except Exception:
            failed_customers += 1
    
    processing_time = (time.time() - start_time) * 1000
    
    return BatchRecommendationResponse(
        message="Batch recommendation generation completed",
        total_customers=total_customers,
        successful_customers=successful_customers,
        failed_customers=failed_customers,
        total_recommendations=total_recommendations,
        processing_time_ms=processing_time,
    )