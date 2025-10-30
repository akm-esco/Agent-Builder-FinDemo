import csv
import json
from elasticsearch import Elasticsearch, helpers
from datetime import datetime

# ============================================================================
# CONFIGURATION
# ============================================================================
# For better security:
# 1. Copy config_example.py to config.py
# 2. Fill in your actual credentials in config.py
# 3. config.py is in .gitignore and won't be committed
# ============================================================================

try:
    from config import ES_ENDPOINT_URL, ES_API_KEY
    print("✓ Using credentials from config.py")
except ImportError:
    # Fallback to example values (CHANGE THESE!)
    print("⚠ Warning: config.py not found. Using example credentials.")
    print("  Copy config_example.py to config.py and update with your credentials.")
    ES_ENDPOINT_URL = "https://your-deployment.es.region.cloud.elastic.cloud:443"
    ES_API_KEY = "your-api-key-here"

INDEX_NAME = "trade-data"
CSV_FILE = "trade_data.csv"
BATCH_SIZE = 1000  # Higher batch size for trades since they're smaller
REQUEST_TIMEOUT = 60
AUTO_DELETE_EXISTING_INDEX = True

# ============================================================================

def create_es_client():
    """Create and return an Elasticsearch client"""
    es_params = {
        "hosts": [ES_ENDPOINT_URL],
        "api_key": ES_API_KEY,
        "request_timeout": REQUEST_TIMEOUT,
        "max_retries": 3,
        "retry_on_timeout": True
    }
    
    try:
        es = Elasticsearch(**es_params)
        if es.ping():
            info = es.info()
            print(f"✓ Connected to Elasticsearch")
            print(f"  Cluster: {info['cluster_name']}")
            print(f"  Version: {info['version']['number']}")
            return es
        else:
            print("✗ Failed to connect")
            return None
    except Exception as e:
        print(f"✗ Connection error: {str(e)}")
        return None

def create_index_with_mapping(es):
    """Create the index with appropriate mappings for trade data"""
    
    info = es.info()
    is_serverless = info.get('version', {}).get('build_flavor') == 'serverless'
    
    mapping = {
        "mappings": {
            "properties": {
                "trade_id": {"type": "keyword"},
                "account_id": {"type": "keyword"},
                "trade_date": {"type": "date", "format": "yyyy-MM-dd"},
                "settlement_date": {"type": "date", "format": "yyyy-MM-dd"},
                "symbol": {"type": "keyword"},
                "action": {"type": "keyword"},
                "quantity": {"type": "integer"},
                "price": {"type": "double"},
                "trade_value": {"type": "double"},
                "commission": {"type": "double"},
                "total_amount": {"type": "double"},
                "trade_type": {"type": "keyword"},
                "status": {"type": "keyword"},
                "exchange": {"type": "keyword"},
                "time_executed": {"type": "keyword"},
                "created_at": {"type": "date", "format": "yyyy-MM-dd HH:mm:ss||strict_date_optional_time||epoch_millis"},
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
            "number_of_shards": 1,  # Lookup mode requires exactly 1 shard
            "number_of_replicas": 1,
            "index": {
                "mode": "lookup"
            }
        }
    
    print(f"  Deployment type: {'Serverless' if is_serverless else 'Managed'}")
    print(f"  Index mode: lookup")
    
    if es.indices.exists(index=INDEX_NAME):
        print(f"⚠ Index '{INDEX_NAME}' already exists.")
        if AUTO_DELETE_EXISTING_INDEX:
            print(f"  Auto-deleting existing index")
            es.indices.delete(index=INDEX_NAME)
            print(f"✓ Deleted existing index")
    
    try:
        es.indices.create(index=INDEX_NAME, body=mapping)
        print(f"✓ Created index '{INDEX_NAME}' with mappings")
        return True
    except Exception as e:
        print(f"✗ Error creating index: {str(e)}")
        return False

def generate_documents(csv_file):
    """Generator function to read CSV and yield documents"""
    with open(csv_file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)
        
        for row in reader:
            doc = {
                "_index": INDEX_NAME,
                "_id": row['trade_id'],
                "_source": {
                    "trade_id": row['trade_id'],
                    "account_id": row['account_id'],
                    "trade_date": row['trade_date'],
                    "settlement_date": row['settlement_date'],
                    "symbol": row['symbol'],
                    "action": row['action'],
                    "quantity": int(row['quantity']),
                    "price": float(row['price']),
                    "trade_value": float(row['trade_value']),
                    "commission": float(row['commission']),
                    "total_amount": float(row['total_amount']),
                    "trade_type": row['trade_type'],
                    "status": row['status'],
                    "exchange": row['exchange'],
                    "time_executed": row['time_executed'] if row['time_executed'] else None,
                    "created_at": row['created_at'],
                    "indexed_at": datetime.now().isoformat()
                }
            }
            yield doc

def upload_documents(es, csv_file):
    """Upload documents to Elasticsearch using bulk API"""
    print(f"\nUploading documents from {csv_file}...")
    print(f"Batch size: {BATCH_SIZE} documents per batch\n")
    
    try:
        success_count = 0
        error_count = 0
        
        for ok, response in helpers.streaming_bulk(
            es,
            generate_documents(csv_file),
            chunk_size=BATCH_SIZE,
            raise_on_error=False,
            max_retries=3
        ):
            if ok:
                success_count += 1
                if success_count % 5000 == 0:
                    print(f"  Uploaded {success_count} documents...")
            else:
                error_count += 1
                if error_count <= 5:  # Only print first 5 errors
                    print(f"✗ Error uploading document: {response}")
        
        print(f"\n✓ Upload complete!")
        print(f"  Successfully uploaded: {success_count:,} documents")
        if error_count > 0:
            print(f"  Errors: {error_count} documents")
        
        es.indices.refresh(index=INDEX_NAME)
        return success_count, error_count
        
    except Exception as e:
        print(f"✗ Error during bulk upload: {str(e)}")
        return 0, 0

def verify_upload(es):
    """Verify the upload by checking document count"""
    try:
        count = es.count(index=INDEX_NAME)['count']
        
        print(f"\n{'='*60}")
        print("VERIFICATION")
        print(f"{'='*60}")
        print(f"Documents in index: {count:,}")
        
        # Sample aggregations
        result = es.search(
            index=INDEX_NAME,
            body={
                "size": 0,
                "aggs": {
                    "by_action": {
                        "terms": {"field": "action", "size": 10}
                    },
                    "by_status": {
                        "terms": {"field": "status", "size": 10}
                    },
                    "top_symbols": {
                        "terms": {"field": "symbol", "size": 15}
                    },
                    "total_volume": {
                        "sum": {"field": "trade_value"}
                    },
                    "avg_trade_size": {
                        "avg": {"field": "trade_value"}
                    }
                }
            }
        )
        
        print(f"\nAction Distribution:")
        for bucket in result['aggregations']['by_action']['buckets']:
            print(f"  {bucket['key']}: {bucket['doc_count']:,}")
        
        print(f"\nStatus Distribution:")
        for bucket in result['aggregations']['by_status']['buckets']:
            print(f"  {bucket['key']}: {bucket['doc_count']:,}")
        
        print(f"\nTop 10 Most Traded Symbols:")
        for bucket in result['aggregations']['top_symbols']['buckets'][:10]:
            print(f"  {bucket['key']}: {bucket['doc_count']:,} trades")
        
        total_volume = result['aggregations']['total_volume']['value']
        avg_trade = result['aggregations']['avg_trade_size']['value']
        print(f"\nTrade Metrics:")
        print(f"  Total Trade Volume: ${total_volume:,.2f}")
        print(f"  Average Trade Size: ${avg_trade:,.2f}")
        
    except Exception as e:
        print(f"\n✗ Error during verification: {str(e)}")

def main():
    print("="*60)
    print("ELASTICSEARCH BULK UPLOADER")
    print("Trade Data")
    print("="*60)
    print(f"\nConfiguration:")
    print(f"  Endpoint: {ES_ENDPOINT_URL}")
    print(f"  Index: {INDEX_NAME}")
    print(f"  CSV: {CSV_FILE}")
    print("="*60)
    
    print("\n[1/4] Connecting to Elasticsearch...")
    es = create_es_client()
    if not es:
        return
    
    print("\n[2/4] Creating/checking index...")
    if not create_index_with_mapping(es):
        return
    
    print("\n[3/4] Counting documents in CSV...")
    with open(CSV_FILE, 'r', encoding='utf-8') as f:
        doc_count = sum(1 for line in f) - 1
    print(f"✓ Found {doc_count:,} documents to upload")
    
    print("\n[4/4] Uploading documents...")
    success_count, error_count = upload_documents(es, CSV_FILE)
    
    if success_count > 0:
        verify_upload(es)
    
    print(f"\n{'='*60}")
    print("UPLOAD COMPLETE")
    print(f"{'='*60}")
    print(f"\nIndex: {INDEX_NAME}")
    print(f"Documents: {success_count:,}")
    print()

if __name__ == "__main__":
    main()

