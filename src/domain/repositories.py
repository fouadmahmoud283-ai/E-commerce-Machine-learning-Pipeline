"""Repository interfaces (ports)."""

from abc import ABC, abstractmethod
from typing import List, Optional
from uuid import UUID

from src.domain.entities import (
    Customer,
    MLModel,
    Product,
    Recommendation,
    RFMMetrics,
    Transaction,
)


class CustomerRepository(ABC):
    """Customer repository interface."""

    @abstractmethod
    async def get_by_id(self, customer_id: UUID) -> Optional[Customer]:
        """Get customer by ID."""
        pass

    @abstractmethod
    async def get_by_external_id(self, external_id: str) -> Optional[Customer]:
        """Get customer by external ID."""
        pass

    @abstractmethod
    async def create(self, customer: Customer) -> Customer:
        """Create new customer."""
        pass

    @abstractmethod
    async def update(self, customer: Customer) -> Customer:
        """Update existing customer."""
        pass

    @abstractmethod
    async def list_all(self, limit: int = 100, offset: int = 0) -> List[Customer]:
        """List all customers with pagination."""
        pass

    @abstractmethod
    async def get_customers_for_segmentation(self) -> List[Customer]:
        """Get customers that need segmentation update."""
        pass


class ProductRepository(ABC):
    """Product repository interface."""

    @abstractmethod
    async def get_by_id(self, product_id: UUID) -> Optional[Product]:
        """Get product by ID."""
        pass

    @abstractmethod
    async def get_by_external_id(self, external_id: str) -> Optional[Product]:
        """Get product by external ID."""
        pass

    @abstractmethod
    async def create(self, product: Product) -> Product:
        """Create new product."""
        pass

    @abstractmethod
    async def update(self, product: Product) -> Product:
        """Update existing product."""
        pass

    @abstractmethod
    async def list_active(self, limit: int = 100, offset: int = 0) -> List[Product]:
        """List active products with pagination."""
        pass

    @abstractmethod
    async def search_by_category(self, category: str) -> List[Product]:
        """Search products by category."""
        pass


class TransactionRepository(ABC):
    """Transaction repository interface."""

    @abstractmethod
    async def get_by_id(self, transaction_id: UUID) -> Optional[Transaction]:
        """Get transaction by ID."""
        pass

    @abstractmethod
    async def create(self, transaction: Transaction) -> Transaction:
        """Create new transaction."""
        pass

    @abstractmethod
    async def get_by_customer(
        self, customer_id: UUID, limit: int = 100, offset: int = 0
    ) -> List[Transaction]:
        """Get transactions for a customer."""
        pass

    @abstractmethod
    async def get_for_rfm_analysis(self) -> List[Transaction]:
        """Get all transactions for RFM analysis."""
        pass

    @abstractmethod
    async def get_customer_purchase_history(
        self, customer_id: UUID
    ) -> List[Transaction]:
        """Get complete purchase history for a customer."""
        pass


class RFMRepository(ABC):
    """RFM metrics repository interface."""

    @abstractmethod
    async def get_by_customer(self, customer_id: UUID) -> Optional[RFMMetrics]:
        """Get RFM metrics for a customer."""
        pass

    @abstractmethod
    async def create_or_update(self, rfm_metrics: RFMMetrics) -> RFMMetrics:
        """Create or update RFM metrics."""
        pass

    @abstractmethod
    async def get_all_current(self) -> List[RFMMetrics]:
        """Get all current RFM metrics."""
        pass

    @abstractmethod
    async def bulk_create_or_update(self, rfm_metrics_list: List[RFMMetrics]) -> None:
        """Bulk create or update RFM metrics."""
        pass


class RecommendationRepository(ABC):
    """Recommendation repository interface."""

    @abstractmethod
    async def get_by_customer(
        self, customer_id: UUID, limit: int = 10
    ) -> List[Recommendation]:
        """Get recommendations for a customer."""
        pass

    @abstractmethod
    async def create(self, recommendation: Recommendation) -> Recommendation:
        """Create new recommendation."""
        pass

    @abstractmethod
    async def bulk_create(self, recommendations: List[Recommendation]) -> None:
        """Bulk create recommendations."""
        pass

    @abstractmethod
    async def delete_expired(self) -> int:
        """Delete expired recommendations."""
        pass

    @abstractmethod
    async def delete_by_customer(self, customer_id: UUID) -> int:
        """Delete all recommendations for a customer."""
        pass


class MLModelRepository(ABC):
    """ML Model repository interface."""

    @abstractmethod
    async def get_by_id(self, model_id: UUID) -> Optional[MLModel]:
        """Get model by ID."""
        pass

    @abstractmethod
    async def get_latest_by_type(self, model_type: str) -> Optional[MLModel]:
        """Get latest model by type."""
        pass

    @abstractmethod
    async def create(self, model: MLModel) -> MLModel:
        """Create new model."""
        pass

    @abstractmethod
    async def update(self, model: MLModel) -> MLModel:
        """Update existing model."""
        pass

    @abstractmethod
    async def list_by_type(self, model_type: str) -> List[MLModel]:
        """List models by type."""
        pass

    @abstractmethod
    async def get_deployed_models(self) -> List[MLModel]:
        """Get all deployed models."""
        pass