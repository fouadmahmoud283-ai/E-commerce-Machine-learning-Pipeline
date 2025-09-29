# ML Pipeline Project - Ecommerce Customer Analytics

A production-ready machine learning pipeline for ecommerce customer segmentation and product recommendation system.

## Features

- **Customer Segmentation**: RFM analysis and clustering using K-Means
- **Product Recommendations**: Collaborative filtering and content-based recommendations
- **Real-time API**: FastAPI endpoints for predictions and analytics
- **Data Pipeline**: Automated data preprocessing and feature engineering
- **Model Management**: Model versioning, training, and deployment
- **Monitoring**: Comprehensive logging and metrics collection
- **Testing**: Unit, integration, and end-to-end tests
- **Containerization**: Docker support for easy deployment

## Architecture

```
├── src/
│   ├── domain/           # Domain models and business logic
│   ├── infrastructure/   # External services and data access
│   ├── application/      # Use cases and services
│   ├── api/             # FastAPI routes and controllers
│   └── main.py          # Application entry point
├── tests/               # Test suite
├── docker/              # Docker configuration
├── config/              # Configuration files
├── data/                # Sample data and datasets
├── models/              # Trained model artifacts
└── scripts/             # Utility scripts
```

## Quick Start

### Prerequisites
- Python 3.9+
- Docker (optional)
- Poetry (recommended) or pip

### Installation

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd machine-learning-pipeline
   ```

2. **Install dependencies**
   ```bash
   # Using Poetry (recommended)
   poetry install
   
   # Using pip
   pip install -r requirements.txt
   ```

3. **Environment setup**
   ```bash
   cp .env.example .env
   # Edit .env file with your configuration
   ```

### Running the Application

#### Local Development
```bash
# Start the FastAPI server
poetry run uvicorn src.main:app --reload --host 0.0.0.0 --port 8000

# Or using Python directly
python -m src.main
```

#### Using Docker
```bash
# Build and run with Docker Compose
docker-compose up --build

# Or build and run manually
docker build -t ml-pipeline .
docker run -p 8000:8000 ml-pipeline
```

### API Documentation

Once the server is running, access:
- **Interactive API docs**: http://localhost:8000/docs
- **ReDoc documentation**: http://localhost:8000/redoc
- **Health check**: http://localhost:8000/health

### Testing

```bash
# Run all tests
poetry run pytest

# Run with coverage
poetry run pytest --cov=src --cov-report=html

# Run specific test categories
poetry run pytest tests/unit/
poetry run pytest tests/integration/
```

## API Endpoints

### Customer Segmentation
- `POST /api/v1/customers/segment` - Segment customers using RFM analysis
- `GET /api/v1/customers/{customer_id}/segment` - Get customer segment

### Product Recommendations
- `GET /api/v1/recommendations/{customer_id}` - Get product recommendations
- `POST /api/v1/recommendations/batch` - Batch recommendations

### Model Management
- `POST /api/v1/models/train` - Train new model
- `GET /api/v1/models/status` - Get model status
- `GET /api/v1/models/metrics` - Get model performance metrics

### Data Management
- `POST /api/v1/data/upload` - Upload training data
- `GET /api/v1/data/stats` - Get data statistics

## Configuration

The application uses environment variables for configuration:

```bash
# Database
DATABASE_URL=sqlite:///./ml_pipeline.db

# Redis (for caching)
REDIS_URL=redis://localhost:6379

# Model settings
MODEL_VERSION=1.0.0
RETRAIN_THRESHOLD=0.1

# API settings
API_V1_STR=/api/v1
PROJECT_NAME=ML Pipeline

# Logging
LOG_LEVEL=INFO
```

## Model Training

### Customer Segmentation Model
The RFM (Recency, Frequency, Monetary) segmentation model uses:
- **Recency**: Days since last purchase
- **Frequency**: Number of transactions
- **Monetary**: Total spent

### Recommendation Model
Hybrid approach combining:
- **Collaborative Filtering**: User-item interactions
- **Content-Based**: Product features similarity
- **Matrix Factorization**: Latent factor models

### Training Pipeline
```bash
# Train customer segmentation model
poetry run python scripts/train_segmentation.py

# Train recommendation model
poetry run python scripts/train_recommendations.py

# Full pipeline training
poetry run python scripts/train_pipeline.py
```

## Deployment

### Production Deployment

1. **Build production image**
   ```bash
   docker build -f docker/Dockerfile.prod -t ml-pipeline:prod .
   ```

2. **Deploy with Docker Compose**
   ```bash
   docker-compose -f docker-compose.prod.yml up -d
   ```

3. **Kubernetes deployment**
   ```bash
   kubectl apply -f k8s/
   ```

### Environment Variables for Production
```bash
ENV=production
DEBUG=false
DATABASE_URL=postgresql://user:pass@db:5432/mlpipeline
REDIS_URL=redis://redis:6379
MODEL_STORAGE_PATH=/app/models
```

## Monitoring and Logging

- **Health checks**: Built-in health endpoint
- **Metrics**: Prometheus metrics collection
- **Logging**: Structured JSON logging
- **Alerting**: Integration with monitoring systems

## Contributing

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add some amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## Testing Strategy

- **Unit Tests**: Test individual components
- **Integration Tests**: Test component interactions
- **End-to-End Tests**: Test complete workflows
- **Performance Tests**: Load and stress testing
- **Model Tests**: Validate model accuracy and performance

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Support

For questions and support:
- Create an issue in the GitHub repository
- Check the documentation in the `docs/` directory
- Review the API documentation at `/docs` endpoint