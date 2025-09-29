"""Generate sample data for testing the ML pipeline."""

import asyncio
import random
import sys
from datetime import datetime, timedelta
from pathlib import Path
from uuid import uuid4

import pandas as pd

# Add src to path
sys.path.append(str(Path(__file__).parent.parent))

from src.core.logging import get_logger, setup_logging
from src.domain.entities import Customer, Product, Transaction
from src.infrastructure.database import SessionLocal
from src.infrastructure.repositories.customer_repository import SQLCustomerRepository
from src.infrastructure.repositories.product_repository import SQLProductRepository
from src.infrastructure.repositories.transaction_repository import SQLTransactionRepository

# Setup logging
setup_logging()
logger = get_logger(__name__)


def generate_customers(num_customers: int = 1000) -> list:
    """Generate sample customers."""
    logger.info(f"Generating {num_customers} sample customers")
    
    customers = []
    first_names = ["John", "Jane", "Mike", "Sarah", "David", "Lisa", "Chris", "Amy", "Tom", "Emma"]
    last_names = ["Smith", "Johnson", "Williams", "Brown", "Jones", "Garcia", "Miller", "Davis", "Wilson", "Moore"]
    
    for i in range(num_customers):
        customer = Customer(
            id=uuid4(),
            external_id=f"CUST_{i+1:06d}",
            email=f"customer{i+1}@example.com",
            first_name=random.choice(first_names),
            last_name=random.choice(last_names),
            registration_date=datetime.now() - timedelta(days=random.randint(30, 730)),
        )
        customers.append(customer)
    
    return customers


def generate_products(num_products: int = 500) -> list:
    """Generate sample products."""
    logger.info(f"Generating {num_products} sample products")
    
    products = []
    categories = ["Electronics", "Clothing", "Home & Garden", "Sports", "Books", "Beauty", "Automotive"]
    brands = ["Brand A", "Brand B", "Brand C", "Brand D", "Brand E"]
    
    product_templates = [
        ("Smartphone", "Electronics", "Mobile Phones"),
        ("Laptop", "Electronics", "Computers"),
        ("T-Shirt", "Clothing", "Shirts"),
        ("Jeans", "Clothing", "Pants"),
        ("Coffee Maker", "Home & Garden", "Kitchen"),
        ("Garden Tool", "Home & Garden", "Tools"),
        ("Running Shoes", "Sports", "Footwear"),
        ("Yoga Mat", "Sports", "Fitness"),
        ("Novel", "Books", "Fiction"),
        ("Cookbook", "Books", "Non-Fiction"),
        ("Face Cream", "Beauty", "Skincare"),
        ("Shampoo", "Beauty", "Hair Care"),
        ("Car Accessories", "Automotive", "Interior"),
        ("Motor Oil", "Automotive", "Maintenance"),
    ]
    
    for i in range(num_products):
        template = random.choice(product_templates)
        product = Product(
            id=uuid4(),
            external_id=f"PROD_{i+1:06d}",
            name=f"{template[0]} {i+1}",
            category=template[1],
            subcategory=template[2],
            brand=random.choice(brands),
            price=round(random.uniform(10.0, 500.0), 2),
            description=f"High-quality {template[0].lower()} from {random.choice(brands)}",
        )
        products.append(product)
    
    return products


def generate_transactions(customers: list, products: list, num_transactions: int = 5000) -> list:
    """Generate sample transactions."""
    logger.info(f"Generating {num_transactions} sample transactions")
    
    transactions = []
    
    for i in range(num_transactions):
        customer = random.choice(customers)
        transaction_date = customer.registration_date + timedelta(
            days=random.randint(0, (datetime.now() - customer.registration_date).days)
        )
        
        # Generate 1-5 items per transaction
        num_items = random.randint(1, 5)
        selected_products = random.sample(products, num_items)
        
        items = []
        total_amount = 0.0
        
        for product in selected_products:
            quantity = random.randint(1, 3)
            unit_price = product.price
            total_price = quantity * unit_price
            total_amount += total_price
            
            items.append({
                "product_id": str(product.id),
                "product_name": product.name,
                "quantity": quantity,
                "unit_price": unit_price,
                "total_price": total_price,
            })
        
        transaction = Transaction(
            id=uuid4(),
            customer_id=customer.id,
            external_transaction_id=f"TXN_{i+1:08d}",
            transaction_date=transaction_date,
            total_amount=total_amount,
            items=items,
            payment_method=random.choice(["Credit Card", "Debit Card", "PayPal", "Cash"]),
        )
        transactions.append(transaction)
    
    return transactions


async def save_data_to_database(customers: list, products: list, transactions: list):
    """Save generated data to database."""
    logger.info("Saving data to database")
    
    db = SessionLocal()
    
    try:
        # Initialize repositories
        customer_repo = SQLCustomerRepository(db)
        product_repo = SQLProductRepository(db)
        transaction_repo = SQLTransactionRepository(db)
        
        # Save customers
        logger.info(f"Saving {len(customers)} customers")
        for customer in customers:
            await customer_repo.create(customer)
        
        # Save products
        logger.info(f"Saving {len(products)} products")
        for product in products:
            await product_repo.create(product)
        
        # Save transactions
        logger.info(f"Saving {len(transactions)} transactions")
        for transaction in transactions:
            await transaction_repo.create(transaction)
        
        logger.info("Data saved successfully")
        
    except Exception as e:
        logger.error(f"Error saving data: {e}")
        raise
    finally:
        db.close()


def save_data_to_csv(customers: list, products: list, transactions: list):
    """Save generated data to CSV files."""
    logger.info("Saving data to CSV files")
    
    # Create data directory
    data_dir = Path("data")
    data_dir.mkdir(exist_ok=True)
    
    # Save customers
    customers_df = pd.DataFrame([
        {
            "id": str(c.id),
            "external_id": c.external_id,
            "email": c.email,
            "first_name": c.first_name,
            "last_name": c.last_name,
            "registration_date": c.registration_date,
        }
        for c in customers
    ])
    customers_df.to_csv(data_dir / "customers.csv", index=False)
    logger.info(f"Saved {len(customers)} customers to customers.csv")
    
    # Save products
    products_df = pd.DataFrame([
        {
            "id": str(p.id),
            "external_id": p.external_id,
            "name": p.name,
            "category": p.category,
            "subcategory": p.subcategory,
            "brand": p.brand,
            "price": p.price,
            "description": p.description,
        }
        for p in products
    ])
    products_df.to_csv(data_dir / "products.csv", index=False)
    logger.info(f"Saved {len(products)} products to products.csv")
    
    # Save transactions
    transactions_data = []
    for t in transactions:
        for item in t.items:
            transactions_data.append({
                "transaction_id": str(t.id),
                "customer_id": str(t.customer_id),
                "external_transaction_id": t.external_transaction_id,
                "transaction_date": t.transaction_date,
                "product_id": item["product_id"],
                "product_name": item["product_name"],
                "quantity": item["quantity"],
                "unit_price": item["unit_price"],
                "total_price": item["total_price"],
                "total_amount": t.total_amount,
                "payment_method": t.payment_method,
            })
    
    transactions_df = pd.DataFrame(transactions_data)
    transactions_df.to_csv(data_dir / "transactions.csv", index=False)
    logger.info(f"Saved {len(transactions)} transactions to transactions.csv")


async def main():
    """Generate sample data."""
    logger.info("Starting sample data generation")
    
    # Generate data
    customers = generate_customers(1000)
    products = generate_products(500)
    transactions = generate_transactions(customers, products, 5000)
    
    # Save to CSV files
    save_data_to_csv(customers, products, transactions)
    
    # Optionally save to database (uncomment if needed)
    # await save_data_to_database(customers, products, transactions)
    
    logger.info("Sample data generation completed")


if __name__ == "__main__":
    asyncio.run(main())