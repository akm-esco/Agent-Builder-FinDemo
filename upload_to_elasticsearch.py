import csv
import json
from elasticsearch import Elasticsearch, helpers
from datetime import datetime
import os
import time

# ============================================================================
# CONFIGURATION - Update these settings for your Elasticsearch cluster
# ============================================================================
# 
# RECOMMENDED: For better security:
# 1. Copy config_example.py to config.py
# 2. Fill in your actual credentials in config.py
# 3. config.py is in .gitignore and won't be committed
#
# Alternatively, use environment variables (see ELASTIC_CLOUD_SETUP.md)
# ============================================================================

# Try to import from config.py first (recommended)
try:
    from config import ES_ENDPOINT_URL, ES_API_KEY
    print("✓ Using credentials from config.py")
    ES_USERNAME = None
    ES_PASSWORD = None
except ImportError:
    # Fallback to hardcoded values (CHANGE THESE!)
    print("⚠ Warning: config.py not found. Using example credentials.")
    print("  Copy config_example.py to config.py and update with your credentials.")
    
    # CONNECTION METHOD 1: Elasticsearch Endpoint URL (RECOMMENDED)
    ES_ENDPOINT_URL = "https://your-deployment.es.region.cloud.elastic.cloud:443"
    
    # Authentication (works with endpoint URL or Cloud ID)
    ES_API_KEY = "your-api-key-here"
    ES_USERNAME = None  # e.g., "elastic" (alternative to API key)
    ES_PASSWORD = None  # e.g., "your-password" (alternative to API key)

# CONNECTION METHOD 2: Elasticsearch Cloud ID (Alternative)
# Only used if ES_ENDPOINT_URL is None
ES_CLOUD_ID = None  # e.g., "my-deployment:dXMtZWFzdC0xLmF3cy5mb3VuZC5pbyQ..."

# CONNECTION METHOD 3: Legacy Host/Port/Scheme (For backwards compatibility)
# Only used if both ES_ENDPOINT_URL and ES_CLOUD_ID are None
ES_HOST = "localhost"
ES_PORT = 9200
ES_SCHEME = "http"

# Index settings
INDEX_NAME = "wealth-management-emails"
CSV_FILE = "wealth_management_emails.csv"

# Bulk upload settings
BATCH_SIZE = 50  # Batch size for semantic text with ELSER
REQUEST_TIMEOUT = 120  # Timeout for requests in seconds
AUTO_DELETE_EXISTING_INDEX = True  # Set to True to automatically delete existing index, False to prompt
BATCH_DELAY = 1  # Delay in seconds between batches to avoid rate limiting
MAX_RETRIES = 10  # Maximum retries for rate limited requests

# ============================================================================

def create_es_client():
    """Create and return an Elasticsearch client"""
    
    # Build connection parameters
    es_params = {
        "request_timeout": REQUEST_TIMEOUT,
        "max_retries": 3,
        "retry_on_timeout": True
    }
    
    # METHOD 1: Endpoint URL (preferred)
    if ES_ENDPOINT_URL:
        print(f"Connecting using Endpoint URL: {ES_ENDPOINT_URL}")
        es_params["hosts"] = [ES_ENDPOINT_URL]
        
        # Add authentication
        if ES_API_KEY:
            es_params["api_key"] = ES_API_KEY
        elif ES_USERNAME and ES_PASSWORD:
            es_params["basic_auth"] = (ES_USERNAME, ES_PASSWORD)
    
    # METHOD 2: Cloud ID (alternative for Elastic Cloud)
    elif ES_CLOUD_ID:
        print(f"Connecting using Cloud ID...")
        es_params["cloud_id"] = ES_CLOUD_ID
        
        # Add authentication
        if ES_API_KEY:
            es_params["api_key"] = ES_API_KEY
        elif ES_USERNAME and ES_PASSWORD:
            es_params["basic_auth"] = (ES_USERNAME, ES_PASSWORD)
        else:
            print("⚠ Warning: No authentication provided for Cloud connection")
    
    # METHOD 3: Legacy host/port/scheme
    else:
        print(f"Connecting using host: {ES_SCHEME}://{ES_HOST}:{ES_PORT}")
        es_params["hosts"] = [f"{ES_SCHEME}://{ES_HOST}:{ES_PORT}"]
        
        # Add authentication
        if ES_API_KEY:
            es_params["api_key"] = ES_API_KEY
        elif ES_USERNAME and ES_PASSWORD:
            es_params["basic_auth"] = (ES_USERNAME, ES_PASSWORD)
    
    # Create client
    try:
        es = Elasticsearch(**es_params)
        
        # Test connection
        if es.ping():
            info = es.info()
            print(f"✓ Successfully connected to Elasticsearch!")
            print(f"  Cluster: {info['cluster_name']}")
            print(f"  Version: {info['version']['number']}")
            
            # Show connection method
            if ES_ENDPOINT_URL:
                print(f"  Connection: Endpoint URL ({ES_ENDPOINT_URL})")
            elif ES_CLOUD_ID:
                print(f"  Connection: Elastic Cloud (Cloud ID)")
            else:
                print(f"  Connection: {ES_SCHEME}://{ES_HOST}:{ES_PORT}")
            
            # Show auth method
            if ES_API_KEY:
                print(f"  Authentication: API Key")
            elif ES_USERNAME:
                print(f"  Authentication: Basic Auth (username: {ES_USERNAME})")
            else:
                print(f"  Authentication: None")
            
            return es
        else:
            print("✗ Failed to connect to Elasticsearch")
            return None
            
    except Exception as e:
        print(f"✗ Error connecting to Elasticsearch: {str(e)}")
        print(f"\nTroubleshooting tips:")
        
        if ES_ENDPOINT_URL:
            print(f"  1. Verify the endpoint URL is correct: {ES_ENDPOINT_URL}")
            print(f"  2. Check your API key or credentials are valid")
            print(f"  3. Ensure Elasticsearch is running and accessible")
            print(f"  4. Verify network connectivity and firewall settings")
            print(f"  5. Test connection: curl {ES_ENDPOINT_URL}")
        elif ES_CLOUD_ID:
            print(f"  1. Verify your Cloud ID is correct")
            print(f"  2. Check your API key or credentials")
            print(f"  3. Ensure your deployment is running in Elastic Cloud")
            print(f"  4. Visit: https://cloud.elastic.co/deployments")
        else:
            print(f"  1. Verify Elasticsearch is running: curl {ES_SCHEME}://{ES_HOST}:{ES_PORT}")
            print(f"  2. Check your connection settings in the script")
            print(f"  3. Verify authentication credentials if required")
            print(f"  4. Check firewall/network settings")
        
        return None

def create_index_with_mapping(es):
    """Create the index with appropriate mappings"""
    
    # Check if running in serverless mode
    info = es.info()
    is_serverless = info.get('version', {}).get('build_flavor') == 'serverless'
    
    # Define index mapping with semantic_text fields for ELSER
    mapping = {
        "mappings": {
            "properties": {
                "thread_id": {"type": "integer"},
                "account_id": {"type": "keyword"},
                "date": {"type": "date", "format": "yyyy-MM-dd"},
                "topic_type": {"type": "keyword"},
                "client_message": {
                    "type": "text",
                    "fields": {
                        "keyword": {"type": "keyword", "ignore_above": 256}
                    }
                },
                "client_message_semantic": {
                    "type": "semantic_text",
                    "inference_id": ".elser-2-elastic"
                },
                "advisor_response": {
                    "type": "text",
                    "fields": {
                        "keyword": {"type": "keyword", "ignore_above": 256}
                    }
                },
                "advisor_response_semantic": {
                    "type": "semantic_text",
                    "inference_id": ".elser-2-elastic"
                },
                "assets_mentioned": {
                    "type": "text",
                    "fields": {
                        "keyword": {"type": "keyword"}
                    }
                },
                "assets_list": {"type": "keyword"},  # Array of individual assets
                "industries_mentioned": {
                    "type": "text",
                    "fields": {
                        "keyword": {"type": "keyword"}
                    }
                },
                "industries_list": {"type": "keyword"},  # Array of individual industries
                "market_event": {"type": "keyword"},
                "indexed_at": {"type": "date"}
            }
        }
    }
    
    # Add settings - mode works in both serverless and managed
    if is_serverless:
        mapping["settings"] = {
            "index": {
                "mode": "lookup"
            }
        }
    else:
        mapping["settings"] = {
            "number_of_shards": 1,
            "number_of_replicas": 1,
            "index": {
                "mode": "lookup",
                "max_result_window": 50000  # Allow retrieving more results
            }
        }
    
    print(f"  Deployment type: {'Serverless' if is_serverless else 'Managed'}")
    print(f"  Index mode: lookup")
    
    # Check if index exists
    if es.indices.exists(index=INDEX_NAME):
        print(f"\n⚠ Index '{INDEX_NAME}' already exists.")
        
        if AUTO_DELETE_EXISTING_INDEX:
            print(f"  Auto-deleting existing index (AUTO_DELETE_EXISTING_INDEX=True)")
            es.indices.delete(index=INDEX_NAME)
            print(f"✓ Deleted existing index '{INDEX_NAME}'")
        else:
            try:
                response = input("Do you want to delete it and recreate? (yes/no): ").lower()
                if response == 'yes':
                    es.indices.delete(index=INDEX_NAME)
                    print(f"✓ Deleted existing index '{INDEX_NAME}'")
                else:
                    print(f"✓ Will append to existing index '{INDEX_NAME}'")
                    return True
            except EOFError:
                print(f"  Running non-interactively, keeping existing index")
                print(f"✓ Will append to existing index '{INDEX_NAME}'")
                return True
    
    # Create index
    try:
        es.indices.create(index=INDEX_NAME, body=mapping)
        print(f"✓ Created index '{INDEX_NAME}' with mappings")
        print(f"✓ Semantic text fields configured with ELSER model (.elser-2-elastic)")
        print(f"  - client_message_semantic: AI-powered semantic search on client messages")
        print(f"  - advisor_response_semantic: AI-powered semantic search on advisor responses")
        return True
    except Exception as e:
        print(f"✗ Error creating index: {str(e)}")
        return False

def generate_documents(csv_file):
    """Generator function to read CSV and yield documents for bulk upload"""
    
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            # Create base document with core fields
            source = {
                "thread_id": int(row['thread_id']),
                "account_id": row['account_id'],
                "date": row['date'],
                "client_message": row['client_message'],
                "client_message_semantic": row['client_message'],  # Semantic text for embeddings
                "advisor_response": row['advisor_response'],
                "advisor_response_semantic": row['advisor_response'],  # Semantic text for embeddings
                "indexed_at": datetime.now().isoformat()
            }
            
            # Add enrichment fields if they exist in the CSV
            if 'topic_type' in row and row['topic_type']:
                source['topic_type'] = row['topic_type']
            
            if 'assets_mentioned' in row and row['assets_mentioned']:
                source['assets_mentioned'] = row['assets_mentioned']
                # Parse assets into array for better searching
                source['assets_list'] = [asset.strip() for asset in row['assets_mentioned'].split(',')]
            
            if 'industries_mentioned' in row and row['industries_mentioned']:
                source['industries_mentioned'] = row['industries_mentioned']
                # Parse industries into array for better searching
                source['industries_list'] = [industry.strip() for industry in row['industries_mentioned'].split(',')]
            
            if 'market_event' in row and row['market_event']:
                source['market_event'] = row['market_event']
            
            # Create document
            doc = {
                "_index": INDEX_NAME,
                "_id": row['thread_id'],  # Use thread_id as document ID
                "_source": source
            }
            
            yield doc

def upload_documents(es, csv_file):
    """Upload documents to Elasticsearch using bulk API with rate limit handling"""
    
    print(f"\nUploading documents from {csv_file}...")
    print(f"Batch size: {BATCH_SIZE} documents per batch")
    print(f"Batch delay: {BATCH_DELAY} seconds (to avoid rate limits)\n")
    
    try:
        # Use bulk helper for efficient uploading
        success_count = 0
        error_count = 0
        batch_count = 0
        
        for ok, response in helpers.streaming_bulk(
            es,
            generate_documents(csv_file),
            chunk_size=BATCH_SIZE,
            raise_on_error=False,
            max_retries=MAX_RETRIES,
            initial_backoff=2,
            max_backoff=60
        ):
            if ok:
                success_count += 1
                if success_count % 100 == 0:
                    print(f"  Uploaded {success_count} documents...")
            else:
                error_count += 1
                # Only print first few errors to avoid console spam
                if error_count <= 5:
                    print(f"✗ Error uploading document: {response}")
                elif error_count == 6:
                    print(f"✗ (Suppressing further error messages...)")
            
            # Add delay after each batch to avoid rate limits
            if (success_count + error_count) % BATCH_SIZE == 0:
                batch_count += 1
                if batch_count % 10 == 0:
                    print(f"  Processed {batch_count} batches, pausing {BATCH_DELAY}s...")
                time.sleep(BATCH_DELAY)
        
        print(f"\n✓ Upload complete!")
        print(f"  Successfully uploaded: {success_count} documents")
        if error_count > 0:
            print(f"  Errors: {error_count} documents")
        
        # Refresh index to make documents searchable
        es.indices.refresh(index=INDEX_NAME)
        
        return success_count, error_count
        
    except Exception as e:
        print(f"✗ Error during bulk upload: {str(e)}")
        return 0, 0

def verify_upload(es, expected_count):
    """Verify the upload by checking document count"""
    
    try:
        # Get document count
        count = es.count(index=INDEX_NAME)['count']
        
        print(f"\n{'='*60}")
        print(f"VERIFICATION")
        print(f"{'='*60}")
        print(f"Documents in index: {count}")
        print(f"Expected documents: {expected_count}")
        
        if count == expected_count:
            print(f"✓ All documents successfully indexed!")
        else:
            print(f"⚠ Document count mismatch!")
        
        # Show some example queries
        print(f"\n{'='*60}")
        print(f"EXAMPLE QUERIES")
        print(f"{'='*60}")
        
        # Check if enrichment fields exist by sampling a document
        sample = es.search(index=INDEX_NAME, body={"size": 1})
        has_enrichment = False
        if sample['hits']['hits']:
            sample_doc = sample['hits']['hits'][0]['_source']
            has_enrichment = 'topic_type' in sample_doc or 'assets_list' in sample_doc
        
        if has_enrichment:
            # Example 1: Search by topic type
            try:
                result = es.search(
                    index=INDEX_NAME,
                    body={
                        "size": 0,
                        "aggs": {
                            "topic_types": {
                                "terms": {"field": "topic_type", "size": 10}
                            }
                        }
                    }
                )
                print("\n1. Email threads by topic type:")
                for bucket in result['aggregations']['topic_types']['buckets']:
                    print(f"   {bucket['key']}: {bucket['doc_count']} threads")
            except:
                pass
            
            # Example 2: Top mentioned assets
            try:
                result = es.search(
                    index=INDEX_NAME,
                    body={
                        "size": 0,
                        "aggs": {
                            "top_assets": {
                                "terms": {"field": "assets_list", "size": 10}
                            }
                        }
                    }
                )
                print("\n2. Most frequently mentioned assets:")
                for bucket in result['aggregations']['top_assets']['buckets']:
                    print(f"   {bucket['key']}: {bucket['doc_count']} times")
            except:
                pass
            
            # Example 3: Top industries
            try:
                result = es.search(
                    index=INDEX_NAME,
                    body={
                        "size": 0,
                        "aggs": {
                            "top_industries": {
                                "terms": {"field": "industries_list", "size": 10}
                            }
                        }
                    }
                )
                print("\n3. Most frequently mentioned industries:")
                for bucket in result['aggregations']['top_industries']['buckets']:
                    print(f"   {bucket['key']}: {bucket['doc_count']} times")
            except:
                pass
        else:
            print("\n✓ Data uploaded without enrichment fields")
            print("  To see asset/industry trends, regenerate with --include-enrichment flag")
        
        # Example 4: Sample search
        result = es.search(
            index=INDEX_NAME,
            body={
                "size": 1,
                "query": {
                    "match": {"client_message": "invest"}
                }
            }
        )
        print("\n4. Sample document (searching for 'invest'):")
        if result['hits']['hits']:
            doc = result['hits']['hits'][0]['_source']
            print(f"   Thread ID: {doc['thread_id']}")
            print(f"   Account: {doc['account_id']}")
            print(f"   Date: {doc['date']}")
            if 'topic_type' in doc:
                print(f"   Topic: {doc['topic_type']}")
            print(f"   Client: {doc['client_message'][:100]}...")
        
    except Exception as e:
        print(f"\n✗ Error during verification: {str(e)}")

def main():
    """Main function to orchestrate the upload"""
    
    print("="*60)
    print("ELASTICSEARCH BULK UPLOADER")
    print("Wealth Management Email Threads")
    print("="*60)
    print(f"\nConfiguration:")
    
    if ES_ENDPOINT_URL:
        print(f"  Connection: Endpoint URL")
        print(f"  URL: {ES_ENDPOINT_URL}")
    elif ES_CLOUD_ID:
        print(f"  Connection: Elastic Cloud (Cloud ID)")
        cloud_name = ES_CLOUD_ID.split(':')[0] if ':' in ES_CLOUD_ID else "Unknown"
        print(f"  Deployment: {cloud_name}")
    else:
        print(f"  Connection: {ES_SCHEME}://{ES_HOST}:{ES_PORT}")
    
    print(f"  Index name: {INDEX_NAME}")
    print(f"  CSV file: {CSV_FILE}")
    print(f"  Batch size: {BATCH_SIZE}")
    print(f"  Request timeout: {REQUEST_TIMEOUT}s")
    print("="*60)
    
    # Step 1: Connect to Elasticsearch
    print("\n[1/4] Connecting to Elasticsearch...")
    es = create_es_client()
    if not es:
        print("\n✗ Failed to connect. Please check your configuration and try again.")
        return
    
    # Step 2: Create index with mapping
    print("\n[2/4] Creating/checking index...")
    if not create_index_with_mapping(es):
        print("\n✗ Failed to create index. Aborting.")
        return
    
    # Step 3: Count documents in CSV
    print("\n[3/4] Counting documents in CSV...")
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        doc_count = sum(1 for line in f) - 1  # Subtract header
    print(f"✓ Found {doc_count} documents to upload")
    
    # Step 4: Upload documents
    print("\n[4/4] Uploading documents...")
    success_count, error_count = upload_documents(es, CSV_FILE)
    
    # Verify upload
    if success_count > 0:
        verify_upload(es, doc_count)
    
    print(f"\n{'='*60}")
    print("UPLOAD COMPLETE")
    print(f"{'='*60}")
    print(f"\nYour data is now available in Elasticsearch!")
    print(f"Index name: {INDEX_NAME}")
    print(f"\nYou can now query your data using:")
    
    if ES_ENDPOINT_URL:
        # Extract base URL for Kibana (remove port if present, add 5601)
        base_url = ES_ENDPOINT_URL.split(':')[0] + '://' + ES_ENDPOINT_URL.split('://')[1].split(':')[0]
        print(f"  - Elasticsearch API: {ES_ENDPOINT_URL}/{INDEX_NAME}/_search")
        if 'elastic.cloud' in ES_ENDPOINT_URL or 'elastic.co' in ES_ENDPOINT_URL:
            print(f"  - Kibana: https://cloud.elastic.co/deployments (access your deployment)")
            print(f"  - Dev Tools in Kibana Console")
        else:
            print(f"  - Kibana: {base_url}:5601")
    elif ES_CLOUD_ID:
        print(f"  - Kibana: https://cloud.elastic.co/deployments (access your deployment)")
        print(f"  - Elasticsearch API: Use your Cloud endpoint")
        print(f"  - Dev Tools in Kibana Console")
    else:
        print(f"  - Kibana: http://{ES_HOST}:5601")
        print(f"  - Elasticsearch API: {ES_SCHEME}://{ES_HOST}:{ES_PORT}/{INDEX_NAME}/_search")
    
    print(f"  - Python elasticsearch client")
    print(f"\nNext steps:")
    print(f"  - Explore data in Kibana Discover")
    print(f"  - Create visualizations and dashboards")
    print(f"  - Run aggregations to find trends")
    print()

if __name__ == "__main__":
    main()
