"""Unit tests for customer segmentation service."""

import pytest
from datetime import datetime, timedelta
from uuid import uuid4

from src.application.segmentation_service import CustomerSegmentationService
from src.domain.entities import Customer, CustomerSegment, Transaction


class MockCustomerRepository:
    """Mock customer repository for testing."""
    
    def __init__(self):
        self.customers = {}
    
    async def get_by_id(self, customer_id):
        return self.customers.get(str(customer_id))
    
    async def get_customers_for_segmentation(self):
        return list(self.customers.values())


class MockTransactionRepository:
    """Mock transaction repository for testing."""
    
    def __init__(self):
        self.transactions = []
    
    async def get_customer_purchase_history(self, customer_id):
        return [t for t in self.transactions if t.customer_id == customer_id]
    
    async def get_for_rfm_analysis(self):
        return self.transactions


class MockRFMRepository:
    """Mock RFM repository for testing."""
    
    def __init__(self):
        self.rfm_metrics = {}
    
    async def get_by_customer(self, customer_id):
        return self.rfm_metrics.get(str(customer_id))
    
    async def create_or_update(self, rfm_metrics):
        self.rfm_metrics[str(rfm_metrics.customer_id)] = rfm_metrics
        return rfm_metrics
    
    async def bulk_create_or_update(self, rfm_metrics_list):
        for rfm in rfm_metrics_list:
            await self.create_or_update(rfm)
    
    async def get_all_current(self):
        return list(self.rfm_metrics.values())


@pytest.fixture
def segmentation_service():
    """Create segmentation service with mock repositories."""
    customer_repo = MockCustomerRepository()
    transaction_repo = MockTransactionRepository()
    rfm_repo = MockRFMRepository()
    
    return CustomerSegmentationService(customer_repo, transaction_repo, rfm_repo)


@pytest.mark.unit
class TestCustomerSegmentationService:
    """Test customer segmentation service."""
    
    def test_calculate_recency_score(self, segmentation_service):
        """Test recency score calculation."""
        service = segmentation_service
        
        # Test different recency values
        assert service._calculate_recency_score(15) == 5  # Very recent
        assert service._calculate_recency_score(45) == 4  # Recent
        assert service._calculate_recency_score(75) == 3  # Moderate
        assert service._calculate_recency_score(120) == 2  # Old
        assert service._calculate_recency_score(200) == 1  # Very old
    
    def test_calculate_frequency_score(self, segmentation_service):
        """Test frequency score calculation."""
        service = segmentation_service
        
        # Test different frequency values
        assert service._calculate_frequency_score(25) == 5  # Very frequent
        assert service._calculate_frequency_score(15) == 4  # Frequent
        assert service._calculate_frequency_score(7) == 3   # Moderate
        assert service._calculate_frequency_score(3) == 2   # Low
        assert service._calculate_frequency_score(1) == 1   # Very low
    
    def test_calculate_monetary_score(self, segmentation_service):
        """Test monetary score calculation."""
        service = segmentation_service
        
        # Test different monetary values
        assert service._calculate_monetary_score(1500) == 5  # Very high
        assert service._calculate_monetary_score(750) == 4   # High
        assert service._calculate_monetary_score(300) == 3   # Moderate
        assert service._calculate_monetary_score(100) == 2   # Low
        assert service._calculate_monetary_score(25) == 1    # Very low
    
    def test_determine_segment_champions(self, segmentation_service):
        """Test segment determination for champions."""
        service = segmentation_service
        
        # Champions: High R, F, M scores
        segment = service._determine_segment(5, 5, 5)
        assert segment == CustomerSegment.CHAMPIONS
        
        segment = service._determine_segment(4, 4, 4)
        assert segment == CustomerSegment.CHAMPIONS
    
    def test_determine_segment_new_customers(self, segmentation_service):
        """Test segment determination for new customers."""
        service = segmentation_service
        
        # New customers: High recency, low frequency and monetary
        segment = service._determine_segment(5, 1, 1)
        assert segment == CustomerSegment.NEW_CUSTOMERS
        
        segment = service._determine_segment(4, 2, 1)
        assert segment == CustomerSegment.NEW_CUSTOMERS
    
    @pytest.mark.asyncio
    async def test_calculate_rfm_metrics_new_customer(self, segmentation_service):
        """Test RFM calculation for customer with no transactions."""
        customer_id = uuid4()
        
        # No transactions for this customer
        rfm_metrics = await segmentation_service.calculate_rfm_metrics(customer_id)
        
        assert rfm_metrics.customer_id == customer_id
        assert rfm_metrics.recency == 999  # High recency for new customers
        assert rfm_metrics.frequency == 0
        assert rfm_metrics.monetary == 0.0
        assert rfm_metrics.segment == CustomerSegment.NEW_CUSTOMERS
    
    @pytest.mark.asyncio
    async def test_calculate_rfm_metrics_with_transactions(self, segmentation_service):
        """Test RFM calculation for customer with transactions."""
        customer_id = uuid4()
        
        # Add some transactions
        transactions = [
            Transaction(
                id=uuid4(),
                customer_id=customer_id,
                external_transaction_id="t1",
                transaction_date=datetime.utcnow() - timedelta(days=10),
                total_amount=100.0,
                items=[],
            ),
            Transaction(
                id=uuid4(),
                customer_id=customer_id,
                external_transaction_id="t2",
                transaction_date=datetime.utcnow() - timedelta(days=20),
                total_amount=150.0,
                items=[],
            ),
        ]
        
        segmentation_service.transaction_repo.transactions.extend(transactions)
        
        rfm_metrics = await segmentation_service.calculate_rfm_metrics(customer_id)
        
        assert rfm_metrics.customer_id == customer_id
        assert rfm_metrics.recency == 10  # Days since last transaction
        assert rfm_metrics.frequency == 2  # Two transactions
        assert rfm_metrics.monetary == 250.0  # Total spent
        assert rfm_metrics.recency_score == 5  # Very recent
        assert rfm_metrics.frequency_score == 2  # Low frequency
        assert rfm_metrics.monetary_score == 3  # Moderate monetary