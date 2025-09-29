"""Training script for customer segmentation model."""

import asyncio
import sys
import time
from pathlib import Path

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.config import get_settings
from src.core.logging import get_logger, setup_logging
from src.application.segmentation_service import CustomerSegmentationService
from src.infrastructure.database import SessionLocal
from src.infrastructure.repositories.customer_repository import SQLCustomerRepository
from src.infrastructure.repositories.rfm_repository import SQLRFMRepository
from src.infrastructure.repositories.transaction_repository import SQLTransactionRepository

# Setup logging
setup_logging()
logger = get_logger(__name__)

async def train_segmentation_model():
    """Train customer segmentation model."""
    logger.info("Starting customer segmentation model training")
    start_time = time.time()
    
    # Get database session
    db = SessionLocal()
    
    try:
        # Initialize repositories
        customer_repo = SQLCustomerRepository(db)
        transaction_repo = SQLTransactionRepository(db)
        rfm_repo = SQLRFMRepository(db)
        
        # Initialize service
        segmentation_service = CustomerSegmentationService(
            customer_repo, transaction_repo, rfm_repo
        )
        
        # Calculate RFM metrics for all customers
        logger.info("Calculating RFM metrics for all customers")
        rfm_metrics = await segmentation_service.batch_calculate_rfm()
        
        # Perform K-Means clustering
        logger.info("Performing K-Means clustering")
        clusters = await segmentation_service.segment_customers_with_kmeans(n_clusters=5)
        
        # Log results
        total_customers = len(rfm_metrics)
        logger.info(f"Processed {total_customers} customers")
        
        # Log segment distribution
        segment_counts = {}
        for metrics in rfm_metrics:
            segment = metrics.segment.value
            segment_counts[segment] = segment_counts.get(segment, 0) + 1
        
        logger.info("Segment distribution:")
        for segment, count in segment_counts.items():
            percentage = (count / total_customers) * 100
            logger.info(f"  {segment}: {count} ({percentage:.1f}%)")
        
        # Log cluster distribution
        logger.info(f"K-Means clusters: {len(clusters)}")
        for cluster_id, customer_ids in clusters.items():
            logger.info(f"  {cluster_id}: {len(customer_ids)} customers")
        
        training_time = time.time() - start_time
        logger.info(f"Training completed in {training_time:.2f} seconds")
        
    except Exception as e:
        logger.error(f"Error during training: {e}")
        raise
    finally:
        db.close()


if __name__ == "__main__":
    asyncio.run(train_segmentation_model())