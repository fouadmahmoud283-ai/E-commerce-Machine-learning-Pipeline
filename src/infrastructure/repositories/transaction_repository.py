"""SQLAlchemy transaction repository implementation."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.entities import Transaction
from src.domain.repositories import TransactionRepository
from src.infrastructure.models import TransactionModel


class SQLTransactionRepository(TransactionRepository):
    """SQLAlchemy implementation of transaction repository."""

    def __init__(self, db: Session):
        """Initialize repository with database session."""
        self.db = db

    async def get_by_id(self, transaction_id: UUID) -> Optional[Transaction]:
        """Get transaction by ID."""
        transaction_model = self.db.query(TransactionModel).filter(
            TransactionModel.id == str(transaction_id)
        ).first()
        
        if transaction_model:
            return self._model_to_entity(transaction_model)
        return None

    async def create(self, transaction: Transaction) -> Transaction:
        """Create new transaction."""
        transaction_model = TransactionModel(
            id=str(transaction.id),
            customer_id=str(transaction.customer_id),
            external_transaction_id=transaction.external_transaction_id,
            transaction_date=transaction.transaction_date,
            total_amount=transaction.total_amount,
            items=transaction.items,
            payment_method=transaction.payment_method,
            status=transaction.status,
        )
        
        self.db.add(transaction_model)
        self.db.commit()
        self.db.refresh(transaction_model)
        
        return self._model_to_entity(transaction_model)

    async def get_by_customer(
        self, customer_id: UUID, limit: int = 100, offset: int = 0
    ) -> List[Transaction]:
        """Get transactions for a customer."""
        transaction_models = (
            self.db.query(TransactionModel)
            .filter(TransactionModel.customer_id == str(customer_id))
            .order_by(TransactionModel.transaction_date.desc())
            .offset(offset)
            .limit(limit)
            .all()
        )
        
        return [self._model_to_entity(model) for model in transaction_models]

    async def get_for_rfm_analysis(self) -> List[Transaction]:
        """Get all transactions for RFM analysis."""
        transaction_models = (
            self.db.query(TransactionModel)
            .filter(TransactionModel.status == "completed")
            .all()
        )
        
        return [self._model_to_entity(model) for model in transaction_models]

    async def get_customer_purchase_history(
        self, customer_id: UUID
    ) -> List[Transaction]:
        """Get complete purchase history for a customer."""
        transaction_models = (
            self.db.query(TransactionModel)
            .filter(TransactionModel.customer_id == str(customer_id))
            .filter(TransactionModel.status == "completed")
            .order_by(TransactionModel.transaction_date.desc())
            .all()
        )
        
        return [self._model_to_entity(model) for model in transaction_models]

    def _model_to_entity(self, model: TransactionModel) -> Transaction:
        """Convert SQLAlchemy model to domain entity."""
        return Transaction(
            id=UUID(model.id),
            customer_id=UUID(model.customer_id),
            external_transaction_id=model.external_transaction_id,
            transaction_date=model.transaction_date,
            total_amount=model.total_amount,
            items=model.items or [],
            payment_method=model.payment_method,
            status=model.status,
            created_at=model.created_at,
        )