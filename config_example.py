# Example Configuration for Elasticsearch
# Copy this file and rename to 'config.py' then fill in your values

# ==============================================================================
# METHOD 1: ENDPOINT URL (RECOMMENDED)
# ==============================================================================

# Provide the full Elasticsearch endpoint URL
# Get this from your Elastic Cloud deployment page (Copy Elasticsearch endpoint)
ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"

# Authentication (API Key is recommended for security)
ES_API_KEY = "VnVhQ2ZHY0JDZGJrU0FtaVl2UkJIUU..."
ES_USERNAME = None
ES_PASSWORD = None

# ==============================================================================
# METHOD 2: CLOUD ID (Alternative for Elastic Cloud)
# ==============================================================================

# ES_ENDPOINT_URL = None
# ES_CLOUD_ID = "my-deployment:dXMtZWFzdC0xLmF3cy5mb3VuZC5pbyQ..."
# ES_API_KEY = "VnVhQ2ZHY0JDZGJrU0FtaVl2UkJIUU..."

# ==============================================================================
# METHOD 3: USERNAME/PASSWORD (Alternative)
# ==============================================================================

# ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"
# ES_USERNAME = "elastic"
# ES_PASSWORD = "your-saved-password"
# ES_API_KEY = None

# ==============================================================================
# METHOD 4: LOCAL ELASTICSEARCH (For development)
# ==============================================================================

# ES_ENDPOINT_URL = "http://localhost:9200"
# ES_API_KEY = None
# ES_USERNAME = None
# ES_PASSWORD = None

# Or use legacy host/port/scheme format:
# ES_ENDPOINT_URL = None
# ES_CLOUD_ID = None
# ES_HOST = "localhost"
# ES_PORT = 9200
# ES_SCHEME = "http"

# ==============================================================================
# INDEX SETTINGS
# ==============================================================================

INDEX_NAME = "wealth-management-emails"
CSV_FILE = "wealth_management_emails.csv"
BATCH_SIZE = 500
REQUEST_TIMEOUT = 60

