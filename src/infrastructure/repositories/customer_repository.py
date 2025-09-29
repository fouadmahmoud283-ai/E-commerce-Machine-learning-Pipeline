"""SQLAlchemy customer repository implementation."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.entities import Customer, CustomerSegment
from src.domain.repositories import CustomerRepository
from src.infrastructure.models import CustomerModel


class SQLCustomerRepository(CustomerRepository):
    """SQLAlchemy implementation of customer repository."""

    def __init__(self, db: Session):
        """Initialize repository with database session."""
        self.db = db

    async def get_by_id(self, customer_id: UUID) -> Optional[Customer]:
        """Get customer by ID."""
        customer_model = self.db.query(CustomerModel).filter(
            CustomerModel.id == str(customer_id)
        ).first()
        
        if customer_model:
            return self._model_to_entity(customer_model)
        return None

    async def get_by_external_id(self, external_id: str) -> Optional[Customer]:
        """Get customer by external ID."""
        customer_model = self.db.query(CustomerModel).filter(
            CustomerModel.external_id == external_id
        ).first()
        
        if customer_model:
            return self._model_to_entity(customer_model)
        return None

    async def create(self, customer: Customer) -> Customer:
        """Create new customer."""
        customer_model = CustomerModel(
            id=str(customer.id),
            external_id=customer.external_id,
            email=customer.email,
            first_name=customer.first_name,
            last_name=customer.last_name,
            registration_date=customer.registration_date,
            last_activity_date=customer.last_activity_date,
            total_orders=customer.total_orders,
            total_spent=customer.total_spent,
            segment=customer.segment.value if customer.segment else None,
            segment_score=customer.segment_score,
        )
        
        self.db.add(customer_model)
        self.db.commit()
        self.db.refresh(customer_model)
        
        return self._model_to_entity(customer_model)

    async def update(self, customer: Customer) -> Customer:
        """Update existing customer."""
        customer_model = self.db.query(CustomerModel).filter(
            CustomerModel.id == str(customer.id)
        ).first()
        
        if not customer_model:
            raise ValueError(f"Customer {customer.id} not found")
        
        customer_model.external_id = customer.external_id
        customer_model.email = customer.email
        customer_model.first_name = customer.first_name
        customer_model.last_name = customer.last_name
        customer_model.registration_date = customer.registration_date
        customer_model.last_activity_date = customer.last_activity_date
        customer_model.total_orders = customer.total_orders
        customer_model.total_spent = customer.total_spent
        customer_model.segment = customer.segment.value if customer.segment else None
        customer_model.segment_score = customer.segment_score
        
        self.db.commit()
        self.db.refresh(customer_model)
        
        return self._model_to_entity(customer_model)

    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Customer]:
        """List all customers with pagination."""
        customer_models = (
            self.db.query(CustomerModel)
            .offset(offset)
            .limit(limit)
            .all()
        )
        
        return [self._model_to_entity(model) for model in customer_models]

    async def get_customers_for_segmentation(self) -> List[Customer]:
        """Get customers that need segmentation update."""
        # For now, return all customers
        # In production, you might want to filter by last segmentation date
        customer_models = self.db.query(CustomerModel).all()
        return [self._model_to_entity(model) for model in customer_models]

    def _model_to_entity(self, model: CustomerModel) -> Customer:
        """Convert SQLAlchemy model to domain entity."""
        segment = None
        if model.segment:
            try:
                segment = CustomerSegment(model.segment)
            except ValueError:
                segment = None
        
        return Customer(
            id=UUID(model.id),
            external_id=model.external_id,
            email=model.email,
            first_name=model.first_name,
            last_name=model.last_name,
            registration_date=model.registration_date,
            last_activity_date=model.last_activity_date,
            total_orders=model.total_orders,
            total_spent=model.total_spent,
            segment=segment,
            segment_score=model.segment_score,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )