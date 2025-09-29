"""Customer segmentation service."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Tuple
from uuid import UUID

from sklearn.cluster import KMeans
from sklearn.preprocessing import StandardScaler

from src.core.logging import get_logger
from src.domain.entities import Customer, CustomerSegment, RFMMetrics, Transaction
from src.domain.repositories import CustomerRepository, RFMRepository, TransactionRepository

logger = get_logger(__name__)


class CustomerSegmentationService:
    """Service for customer segmentation using RFM analysis."""

    def __init__(
        self,
        customer_repo: CustomerRepository,
        transaction_repo: TransactionRepository,
        rfm_repo: RFMRepository,
    ):
        """Initialize segmentation service."""
        self.customer_repo = customer_repo
        self.transaction_repo = transaction_repo
        self.rfm_repo = rfm_repo
        self.scaler = StandardScaler()

    async def calculate_rfm_metrics(self, customer_id: UUID) -> RFMMetrics:
        """Calculate RFM metrics for a single customer."""
        logger.info(f"Calculating RFM metrics for customer {customer_id}")
        
        # Get customer transactions
        transactions = await self.transaction_repo.get_customer_purchase_history(customer_id)
        
        if not transactions:
            # Handle new customers with no transactions
            return RFMMetrics(
                customer_id=customer_id,
                recency=999,  # High recency for new customers
                frequency=0,
                monetary=0.0,
                recency_score=1,
                frequency_score=1,
                monetary_score=1,
                rfm_score="111",
                segment=CustomerSegment.NEW_CUSTOMERS,
            )

        # Calculate metrics
        latest_transaction = max(transactions, key=lambda t: t.transaction_date)
        recency = (datetime.utcnow() - latest_transaction.transaction_date).days
        frequency = len(transactions)
        monetary = sum(t.total_amount for t in transactions)

        # Calculate scores (1-5 scale)
        recency_score = self._calculate_recency_score(recency)
        frequency_score = self._calculate_frequency_score(frequency)
        monetary_score = self._calculate_monetary_score(monetary)

        rfm_score = f"{recency_score}{frequency_score}{monetary_score}"
        segment = self._determine_segment(recency_score, frequency_score, monetary_score)

        return RFMMetrics(
            customer_id=customer_id,
            recency=recency,
            frequency=frequency,
            monetary=monetary,
            recency_score=recency_score,
            frequency_score=frequency_score,
            monetary_score=monetary_score,
            rfm_score=rfm_score,
            segment=segment,
        )

    async def batch_calculate_rfm(self) -> List[RFMMetrics]:
        """Calculate RFM metrics for all customers."""
        logger.info("Starting batch RFM calculation")
        
        customers = await self.customer_repo.get_customers_for_segmentation()
        rfm_metrics = []

        for customer in customers:
            try:
                metrics = await self.calculate_rfm_metrics(customer.id)
                rfm_metrics.append(metrics)
            except Exception as e:
                logger.error(f"Error calculating RFM for customer {customer.id}: {e}")

        # Save metrics
        await self.rfm_repo.bulk_create_or_update(rfm_metrics)
        
        logger.info(f"Completed RFM calculation for {len(rfm_metrics)} customers")
        return rfm_metrics

    async def segment_customers_with_kmeans(
        self, n_clusters: int = 5
    ) -> Dict[str, List[UUID]]:
        """Segment customers using K-Means clustering on RFM scores."""
        logger.info(f"Starting K-Means customer segmentation with {n_clusters} clusters")
        
        # Get all current RFM metrics
        all_rfm = await self.rfm_repo.get_all_current()
        
        if len(all_rfm) < n_clusters:
            logger.warning(f"Not enough customers ({len(all_rfm)}) for {n_clusters} clusters")
            return {}

        # Prepare data for clustering
        rfm_data = pd.DataFrame([
            {
                'customer_id': str(rfm.customer_id),
                'recency': rfm.recency,
                'frequency': rfm.frequency,
                'monetary': rfm.monetary,
            }
            for rfm in all_rfm
        ])

        # Scale features
        features = ['recency', 'frequency', 'monetary']
        scaled_features = self.scaler.fit_transform(rfm_data[features])

        # Apply K-Means
        kmeans = KMeans(n_clusters=n_clusters, random_state=42, n_init=10)
        clusters = kmeans.fit_predict(scaled_features)

        # Group customers by cluster
        customer_clusters = {}
        for i, customer_id in enumerate(rfm_data['customer_id']):
            cluster_id = f"cluster_{clusters[i]}"
            if cluster_id not in customer_clusters:
                customer_clusters[cluster_id] = []
            customer_clusters[cluster_id].append(UUID(customer_id))

        logger.info(f"Completed K-Means segmentation: {len(customer_clusters)} clusters")
        return customer_clusters

    def _calculate_recency_score(self, recency: int) -> int:
        """Calculate recency score (1-5, where 5 is most recent)."""
        if recency <= 30:
            return 5
        elif recency <= 60:
            return 4
        elif recency <= 90:
            return 3
        elif recency <= 180:
            return 2
        else:
            return 1

    def _calculate_frequency_score(self, frequency: int) -> int:
        """Calculate frequency score (1-5, where 5 is most frequent)."""
        if frequency >= 20:
            return 5
        elif frequency >= 10:
            return 4
        elif frequency >= 5:
            return 3
        elif frequency >= 2:
            return 2
        else:
            return 1

    def _calculate_monetary_score(self, monetary: float) -> int:
        """Calculate monetary score (1-5, where 5 is highest value)."""
        if monetary >= 1000:
            return 5
        elif monetary >= 500:
            return 4
        elif monetary >= 200:
            return 3
        elif monetary >= 50:
            return 2
        else:
            return 1

    def _determine_segment(
        self, recency_score: int, frequency_score: int, monetary_score: int
    ) -> CustomerSegment:
        """Determine customer segment based on RFM scores."""
        # Champions: High value, frequent, recent customers
        if recency_score >= 4 and frequency_score >= 4 and monetary_score >= 4:
            return CustomerSegment.CHAMPIONS
        
        # Loyal Customers: High frequency and monetary, but not necessarily recent
        elif frequency_score >= 4 and monetary_score >= 4:
            return CustomerSegment.LOYAL_CUSTOMERS
        
        # Potential Loyalists: Recent customers with good frequency or monetary
        elif recency_score >= 4 and (frequency_score >= 3 or monetary_score >= 3):
            return CustomerSegment.POTENTIAL_LOYALISTS
        
        # New Customers: Recent but low frequency and monetary
        elif recency_score >= 4 and frequency_score <= 2 and monetary_score <= 2:
            return CustomerSegment.NEW_CUSTOMERS
        
        # Promising: Good recency and some frequency/monetary
        elif recency_score >= 3 and frequency_score >= 2 and monetary_score >= 2:
            return CustomerSegment.PROMISING
        
        # Need Attention: Declining recency but good historical value
        elif recency_score == 3 and frequency_score >= 3 and monetary_score >= 3:
            return CustomerSegment.NEED_ATTENTION
        
        # About to Sleep: Low recency but some historical value
        elif recency_score == 2 and frequency_score >= 2 and monetary_score >= 2:
            return CustomerSegment.ABOUT_TO_SLEEP
        
        # At Risk: Low recency but high historical value
        elif recency_score <= 2 and frequency_score >= 4 and monetary_score >= 4:
            return CustomerSegment.AT_RISK
        
        # Cannot Lose Them: Very high value but very low recency
        elif recency_score == 1 and frequency_score >= 4 and monetary_score >= 5:
            return CustomerSegment.CANNOT_LOSE_THEM
        
        # Hibernating: Low activity across all metrics
        elif recency_score <= 2 and frequency_score <= 2 and monetary_score <= 2:
            return CustomerSegment.HIBERNATING
        
        # Lost: Very low recency with some historical activity
        elif recency_score == 1:
            return CustomerSegment.LOST
        
        # Default fallback
        else:
            return CustomerSegment.NEED_ATTENTION