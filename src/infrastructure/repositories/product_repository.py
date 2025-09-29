"""SQLAlchemy product repository implementation."""

from typing import List, Optional
from uuid import UUID

from sqlalchemy.orm import Session

from src.domain.entities import Product
from src.domain.repositories import ProductRepository
from src.infrastructure.models import ProductModel


class SQLProductRepository(ProductRepository):
    """SQLAlchemy implementation of product repository."""

    def __init__(self, db: Session):
        """Initialize repository with database session."""
        self.db = db

    async def get_by_id(self, product_id: UUID) -> Optional[Product]:
        """Get product by ID."""
        product_model = self.db.query(ProductModel).filter(
            ProductModel.id == str(product_id)
        ).first()
        
        if product_model:
            return self._model_to_entity(product_model)
        return None

    async def get_by_external_id(self, external_id: str) -> Optional[Product]:
        """Get product by external ID."""
        product_model = self.db.query(ProductModel).filter(
            ProductModel.external_id == external_id
        ).first()
        
        if product_model:
            return self._model_to_entity(product_model)
        return None

    async def create(self, product: Product) -> Product:
        """Create new product."""
        product_model = ProductModel(
            id=str(product.id),
            external_id=product.external_id,
            name=product.name,
            category=product.category,
            subcategory=product.subcategory,
            price=product.price,
            description=product.description,
            brand=product.brand,
            features=product.features,
            is_active=product.is_active,
        )
        
        self.db.add(product_model)
        self.db.commit()
        self.db.refresh(product_model)
        
        return self._model_to_entity(product_model)

    async def update(self, product: Product) -> Product:
        """Update existing product."""
        product_model = self.db.query(ProductModel).filter(
            ProductModel.id == str(product.id)
        ).first()
        
        if not product_model:
            raise ValueError(f"Product {product.id} not found")
        
        product_model.external_id = product.external_id
        product_model.name = product.name
        product_model.category = product.category
        product_model.subcategory = product.subcategory
        product_model.price = product.price
        product_model.description = product.description
        product_model.brand = product.brand
        product_model.features = product.features
        product_model.is_active = product.is_active
        
        self.db.commit()
        self.db.refresh(product_model)
        
        return self._model_to_entity(product_model)

    async def list_active(self, limit: int = 100, offset: int = 0) -> List[Product]:
        """List active products with pagination."""
        product_models = (
            self.db.query(ProductModel)
            .filter(ProductModel.is_active == True)
            .offset(offset)
            .limit(limit)
            .all()
        )
        
        return [self._model_to_entity(model) for model in product_models]

    async def search_by_category(self, category: str) -> List[Product]:
        """Search products by category."""
        product_models = (
            self.db.query(ProductModel)
            .filter(ProductModel.category == category)
            .filter(ProductModel.is_active == True)
            .all()
        )
        
        return [self._model_to_entity(model) for model in product_models]

    def _model_to_entity(self, model: ProductModel) -> Product:
        """Convert SQLAlchemy model to domain entity."""
        return Product(
            id=UUID(model.id),
            external_id=model.external_id,
            name=model.name,
            category=model.category,
            subcategory=model.subcategory,
            price=model.price,
            description=model.description,
            brand=model.brand,
            features=model.features,
            is_active=model.is_active,
            created_at=model.created_at,
            updated_at=model.updated_at,
        )