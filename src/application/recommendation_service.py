"""Product recommendation service."""

import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Tuple
from uuid import UUID

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
from sklearn.neighbors import NearestNeighbors

from src.core.logging import get_logger
from src.domain.entities import Customer, Product, Recommendation, Transaction
from src.domain.repositories import (
    CustomerRepository,
    ProductRepository,
    RecommendationRepository,
    TransactionRepository,
)

logger = get_logger(__name__)


class RecommendationService:
    """Service for product recommendations."""

    def __init__(
        self,
        customer_repo: CustomerRepository,
        product_repo: ProductRepository,
        transaction_repo: TransactionRepository,
        recommendation_repo: RecommendationRepository,
    ):
        """Initialize recommendation service."""
        self.customer_repo = customer_repo
        self.product_repo = product_repo
        self.transaction_repo = transaction_repo
        self.recommendation_repo = recommendation_repo
        self.tfidf_vectorizer = TfidfVectorizer(max_features=1000, stop_words='english')

    async def generate_recommendations(
        self,
        customer_id: UUID,
        num_recommendations: int = 10,
        algorithms: Optional[List[str]] = None,
    ) -> List[Recommendation]:
        """Generate product recommendations for a customer."""
        logger.info(f"Generating recommendations for customer {customer_id}")

        if algorithms is None:
            algorithms = ["collaborative", "content_based", "popularity"]

        all_recommendations = []

        # Get customer and their purchase history
        customer = await self.customer_repo.get_by_id(customer_id)
        if not customer:
            logger.warning(f"Customer {customer_id} not found")
            return []

        customer_transactions = await self.transaction_repo.get_by_customer(customer_id)

        # Generate recommendations using different algorithms
        for algorithm in algorithms:
            try:
                if algorithm == "collaborative":
                    recs = await self._collaborative_filtering(
                        customer_id, customer_transactions, num_recommendations // len(algorithms)
                    )
                elif algorithm == "content_based":
                    recs = await self._content_based_filtering(
                        customer_id, customer_transactions, num_recommendations // len(algorithms)
                    )
                elif algorithm == "popularity":
                    recs = await self._popularity_based(
                        customer_id, customer_transactions, num_recommendations // len(algorithms)
                    )
                else:
                    continue

                all_recommendations.extend(recs)
            except Exception as e:
                logger.error(f"Error in {algorithm} algorithm: {e}")

        # Remove duplicates and sort by score
        unique_recommendations = self._remove_duplicate_recommendations(all_recommendations)
        final_recommendations = sorted(
            unique_recommendations, key=lambda x: x.score, reverse=True
        )[:num_recommendations]

        # Save recommendations
        await self.recommendation_repo.bulk_create(final_recommendations)

        logger.info(f"Generated {len(final_recommendations)} recommendations for customer {customer_id}")
        return final_recommendations

    async def _collaborative_filtering(
        self,
        customer_id: UUID,
        customer_transactions: List[Transaction],
        num_recommendations: int,
    ) -> List[Recommendation]:
        """Generate recommendations using collaborative filtering."""
        logger.info("Generating collaborative filtering recommendations")

        # Get all transactions for user-item matrix
        all_transactions = await self.transaction_repo.get_for_rfm_analysis()
        
        if len(all_transactions) < 10:
            logger.warning("Not enough transaction data for collaborative filtering")
            return []

        # Create user-item matrix
        user_item_matrix = self._create_user_item_matrix(all_transactions)
        
        if str(customer_id) not in user_item_matrix.index:
            logger.warning(f"Customer {customer_id} not found in user-item matrix")
            return []

        # Find similar users using KNN
        model = NearestNeighbors(metric='cosine', algorithm='brute', n_neighbors=10)
        model.fit(user_item_matrix.values)

        # Get customer's row
        customer_row = user_item_matrix.loc[str(customer_id)].values.reshape(1, -1)
        distances, indices = model.kneighbors(customer_row)

        # Get recommendations from similar users
        similar_users = user_item_matrix.iloc[indices[0][1:]]  # Exclude the customer themselves
        
        # Calculate scores for products not purchased by the customer
        customer_products = set(user_item_matrix.loc[str(customer_id)][
            user_item_matrix.loc[str(customer_id)] > 0
        ].index)

        product_scores = {}
        for product in user_item_matrix.columns:
            if product not in customer_products:
                # Calculate weighted score from similar users
                score = (similar_users[product] * (1 - distances[0][1:])).sum()
                if score > 0:
                    product_scores[product] = score

        # Convert to recommendations
        recommendations = []
        sorted_products = sorted(product_scores.items(), key=lambda x: x[1], reverse=True)
        
        for i, (product_id, score) in enumerate(sorted_products[:num_recommendations]):
            try:
                recommendation = Recommendation(
                    id=None,
                    customer_id=customer_id,
                    product_id=UUID(product_id),
                    score=float(score),
                    reason="Customers with similar preferences also bought this item",
                    algorithm="collaborative_filtering",
                    context={"similar_users_count": len(similar_users)},
                )
                recommendations.append(recommendation)
            except ValueError:
                # Skip invalid UUIDs
                continue

        return recommendations

    async def _content_based_filtering(
        self,
        customer_id: UUID,
        customer_transactions: List[Transaction],
        num_recommendations: int,
    ) -> List[Recommendation]:
        """Generate recommendations using content-based filtering."""
        logger.info("Generating content-based recommendations")

        if not customer_transactions:
            logger.warning("No transaction history for content-based filtering")
            return []

        # Get all active products
        all_products = await self.product_repo.list_active(limit=1000)
        
        if len(all_products) < 10:
            logger.warning("Not enough products for content-based filtering")
            return []

        # Create product feature matrix
        products_df = pd.DataFrame([
            {
                'id': str(product.id),
                'category': product.category or '',
                'subcategory': product.subcategory or '',
                'brand': product.brand or '',
                'description': product.description or '',
                'name': product.name or '',
            }
            for product in all_products
        ])

        # Combine text features
        products_df['features'] = (
            products_df['category'] + ' ' +
            products_df['subcategory'] + ' ' +
            products_df['brand'] + ' ' +
            products_df['description'] + ' ' +
            products_df['name']
        )

        # Create TF-IDF matrix
        tfidf_matrix = self.tfidf_vectorizer.fit_transform(products_df['features'])
        
        # Get customer's purchased products
        purchased_product_ids = []
        for transaction in customer_transactions:
            if transaction.items:
                for item in transaction.items:
                    if 'product_id' in item:
                        purchased_product_ids.append(item['product_id'])

        if not purchased_product_ids:
            logger.warning("No product IDs found in customer transactions")
            return []

        # Calculate similarity with purchased products
        product_scores = {}
        purchased_indices = []
        
        for product_id in purchased_product_ids:
            try:
                idx = products_df[products_df['id'] == str(product_id)].index
                if len(idx) > 0:
                    purchased_indices.append(idx[0])
            except Exception:
                continue

        if not purchased_indices:
            logger.warning("No matching products found for customer purchases")
            return []

        # Calculate average similarity with purchased products
        for i, product_id in enumerate(products_df['id']):
            if product_id not in [str(pid) for pid in purchased_product_ids]:
                similarities = []
                for purchased_idx in purchased_indices:
                    similarity = cosine_similarity(
                        tfidf_matrix[i], tfidf_matrix[purchased_idx]
                    )[0][0]
                    similarities.append(similarity)
                
                avg_similarity = np.mean(similarities) if similarities else 0
                if avg_similarity > 0.1:  # Threshold for relevance
                    product_scores[product_id] = avg_similarity

        # Convert to recommendations
        recommendations = []
        sorted_products = sorted(product_scores.items(), key=lambda x: x[1], reverse=True)
        
        for product_id, score in sorted_products[:num_recommendations]:
            try:
                recommendation = Recommendation(
                    id=None,
                    customer_id=customer_id,
                    product_id=UUID(product_id),
                    score=float(score),
                    reason="Similar to products you've purchased before",
                    algorithm="content_based_filtering",
                    context={"purchased_products_count": len(purchased_product_ids)},
                )
                recommendations.append(recommendation)
            except ValueError:
                continue

        return recommendations

    async def _popularity_based(
        self,
        customer_id: UUID,
        customer_transactions: List[Transaction],
        num_recommendations: int,
    ) -> List[Recommendation]:
        """Generate recommendations using popularity-based approach."""
        logger.info("Generating popularity-based recommendations")

        # Get all transactions to calculate popularity
        all_transactions = await self.transaction_repo.get_for_rfm_analysis()
        
        # Calculate product popularity (frequency of purchase)
        product_popularity = {}
        customer_purchased_products = set()

        # Track what the customer has already purchased
        for transaction in customer_transactions:
            if transaction.items:
                for item in transaction.items:
                    if 'product_id' in item:
                        customer_purchased_products.add(item['product_id'])

        # Calculate popularity scores
        for transaction in all_transactions:
            if transaction.items:
                for item in transaction.items:
                    if 'product_id' in item:
                        product_id = item['product_id']
                        if product_id not in customer_purchased_products:
                            product_popularity[product_id] = product_popularity.get(product_id, 0) + 1

        if not product_popularity:
            logger.warning("No popular products found")
            return []

        # Convert to recommendations
        recommendations = []
        sorted_products = sorted(product_popularity.items(), key=lambda x: x[1], reverse=True)
        
        max_popularity = sorted_products[0][1] if sorted_products else 1
        
        for product_id, popularity in sorted_products[:num_recommendations]:
            try:
                normalized_score = popularity / max_popularity
                recommendation = Recommendation(
                    id=None,
                    customer_id=customer_id,
                    product_id=UUID(product_id),
                    score=normalized_score,
                    reason="Popular among other customers",
                    algorithm="popularity_based",
                    context={"purchase_count": popularity, "total_customers": len(set(t.customer_id for t in all_transactions))},
                )
                recommendations.append(recommendation)
            except ValueError:
                continue

        return recommendations

    def _create_user_item_matrix(self, transactions: List[Transaction]) -> pd.DataFrame:
        """Create user-item interaction matrix."""
        # Prepare data for matrix
        interactions = []
        for transaction in transactions:
            if transaction.items:
                for item in transaction.items:
                    if 'product_id' in item:
                        interactions.append({
                            'customer_id': str(transaction.customer_id),
                            'product_id': item['product_id'],
                            'quantity': item.get('quantity', 1),
                        })

        if not interactions:
            return pd.DataFrame()

        # Create DataFrame and pivot to matrix
        interactions_df = pd.DataFrame(interactions)
        user_item_matrix = interactions_df.pivot_table(
            index='customer_id',
            columns='product_id',
            values='quantity',
            fill_value=0,
            aggfunc='sum'
        )

        return user_item_matrix

    def _remove_duplicate_recommendations(
        self, recommendations: List[Recommendation]
    ) -> List[Recommendation]:
        """Remove duplicate recommendations, keeping the highest scored ones."""
        seen_products = set()
        unique_recommendations = []

        # Sort by score descending
        sorted_recs = sorted(recommendations, key=lambda x: x.score, reverse=True)

        for rec in sorted_recs:
            if rec.product_id not in seen_products:
                seen_products.add(rec.product_id)
                unique_recommendations.append(rec)

        return unique_recommendations

    async def get_customer_recommendations(
        self, customer_id: UUID, limit: int = 10
    ) -> List[Recommendation]:
        """Get existing recommendations for a customer."""
        return await self.recommendation_repo.get_by_customer(customer_id, limit)

    async def cleanup_expired_recommendations(self) -> int:
        """Clean up expired recommendations."""
        logger.info("Cleaning up expired recommendations")
        count = await self.recommendation_repo.delete_expired()
        logger.info(f"Deleted {count} expired recommendations")
        return count