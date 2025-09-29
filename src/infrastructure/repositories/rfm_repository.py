"""SQLAlchemy RFM repository implementation."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.entities import CustomerSegment, RFMMetrics
from src.domain.repositories import RFMRepository
from src.infrastructure.models import RFMModel


class SQLRFMRepository(RFMRepository):
    """SQLAlchemy implementation of RFM repository."""

    def __init__(self, db: Session):
        """Initialize repository with database session."""
        self.db = db

    async def get_by_customer(self, customer_id: UUID) -> Optional[RFMMetrics]:
        """Get RFM metrics for a customer."""
        rfm_model = (
            self.db.query(RFMModel)
            .filter(RFMModel.customer_id == str(customer_id))
            .first()
        )
        
        if rfm_model:
            return self._model_to_entity(rfm_model)
        return None

    async def create_or_update(self, rfm_metrics: RFMMetrics) -> RFMMetrics:
        """Create or update RFM metrics."""
        existing = (
            self.db.query(RFMModel)
            .filter(RFMModel.customer_id == str(rfm_metrics.customer_id))
            .first()
        )
        
        if existing:
            # Update existing
            existing.recency = rfm_metrics.recency
            existing.frequency = rfm_metrics.frequency
            existing.monetary = rfm_metrics.monetary
            existing.recency_score = rfm_metrics.recency_score
            existing.frequency_score = rfm_metrics.frequency_score
            existing.monetary_score = rfm_metrics.monetary_score
            existing.rfm_score = rfm_metrics.rfm_score
            existing.segment = rfm_metrics.segment.value
            existing.calculated_at = rfm_metrics.calculated_at
        else:
            # Create new
            rfm_model = RFMModel(
                customer_id=str(rfm_metrics.customer_id),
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
            self.db.add(rfm_model)
        
        self.db.commit()
        
        # Return updated entity
        updated_model = (
            self.db.query(RFMModel)
            .filter(RFMModel.customer_id == str(rfm_metrics.customer_id))
            .first()
        )
        return self._model_to_entity(updated_model)

    async def get_all_current(self) -> List[RFMMetrics]:
        """Get all current RFM metrics."""
        rfm_models = self.db.query(RFMModel).all()
        return [self._model_to_entity(model) for model in rfm_models]

    async def bulk_create_or_update(self, rfm_metrics_list: List[RFMMetrics]) -> None:
        """Bulk create or update RFM metrics."""
        for rfm_metrics in rfm_metrics_list:
            await self.create_or_update(rfm_metrics)

    def _model_to_entity(self, model: RFMModel) -> RFMMetrics:
        """Convert SQLAlchemy model to domain entity."""
        segment = CustomerSegment(model.segment)
        
        return RFMMetrics(
            customer_id=UUID(model.customer_id),
            recency=model.recency,
            frequency=model.frequency,
            monetary=model.monetary,
            recency_score=model.recency_score,
            frequency_score=model.frequency_score,
            monetary_score=model.monetary_score,
            rfm_score=model.rfm_score,
            segment=segment,
            calculated_at=model.calculated_at,
        )