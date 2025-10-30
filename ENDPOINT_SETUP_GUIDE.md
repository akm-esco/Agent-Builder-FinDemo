# Elasticsearch Endpoint URL Setup Guide

This guide shows you how to connect to Elasticsearch using an **Endpoint URL** instead of a Cloud ID.

## Why Use Endpoint URL?

- ✅ **More direct** - Simpler connection string
- ✅ **Universal** - Works for Cloud, local, and self-managed deployments
- ✅ **Familiar format** - Standard HTTP/HTTPS URL format
- ✅ **Easier debugging** - Can test with curl directly
- ✅ **Better portability** - Same format across different environments

## Quick Start

### Step 1: Get Your Elasticsearch Endpoint URL

#### For Elastic Cloud:

1. Go to [https://cloud.elastic.co](https://cloud.elastic.co)
2. Click on your deployment
3. On the deployment page, look for **"Elasticsearch"** section
4. Click **"Copy endpoint"** or copy the URL shown (e.g., `https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243`)

#### For Local Elasticsearch:

```
http://localhost:9200
```

#### For Self-Managed Cluster:

```
https://your-elasticsearch-server.com:9200
```

### Step 2: Get Your API Key (Recommended) or Credentials

#### Option A: API Key (Recommended - More Secure)

**In Kibana:**
1. Go to **Stack Management** → **Security** → **API Keys**
2. Click **"Create API key"**
3. Name it (e.g., `data-upload-key`)
4. Set expiration (e.g., 30 days or longer)
5. Click **"Create"** and copy the key immediately

**Using curl:**
```bash
curl -X POST "YOUR_ENDPOINT_URL/_security/api_key" \
  -u "elastic:YOUR_PASSWORD" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "data-upload-key",
    "expiration": "30d"
  }'
```

#### Option B: Username/Password

Use the `elastic` superuser credentials provided when you created your deployment.

### Step 3: Configure the Upload Script

Open `upload_to_elasticsearch.py` and update lines 21-27:

```python
# CONNECTION METHOD 1: Elasticsearch Endpoint URL (RECOMMENDED)
ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"

# Authentication (API Key recommended)
ES_API_KEY = "VnVhQ2ZHY0JDZGJrU..."  # Your API key here
ES_USERNAME = None
ES_PASSWORD = None
```

**Or with username/password:**

```python
ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"
ES_API_KEY = None
ES_USERNAME = "elastic"
ES_PASSWORD = "your-password-here"
```

### Step 4: Test Connection

Before running the full upload, test your connection:

```bash
# Test with curl
curl -X GET "YOUR_ENDPOINT_URL/_cluster/health" \
  -H "Authorization: ApiKey YOUR_API_KEY"

# Or with username/password
curl -X GET "YOUR_ENDPOINT_URL/_cluster/health" \
  -u "elastic:YOUR_PASSWORD"
```

If you see a JSON response with cluster health info, you're connected! ✅

### Step 5: Run the Upload Script

```bash
cd Finance_Demo
python3 upload_to_elasticsearch.py
```

You should see:
```
============================================================
ELASTICSEARCH BULK UPLOADER
============================================================

Configuration:
  Connection: Endpoint URL
  URL: https://my-deployment-abc123.es...
  Index name: wealth-management-emails
  
[1/4] Connecting to Elasticsearch...
Connecting using Endpoint URL: https://...
✓ Successfully connected to Elasticsearch!
  Cluster: my-deployment-name
  Version: 8.11.0
  Connection: Endpoint URL (https://...)
  Authentication: API Key
...
```

## Configuration Examples

### Example 1: Elastic Cloud with API Key (Recommended)

```python
ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"
ES_API_KEY = "VnVhQ2ZHY0JDZGJrU0FtaVl2UkJIUU..."
ES_USERNAME = None
ES_PASSWORD = None
ES_CLOUD_ID = None
```

### Example 2: Elastic Cloud with Username/Password

```python
ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"
ES_API_KEY = None
ES_USERNAME = "elastic"
ES_PASSWORD = "YourPasswordHere"
ES_CLOUD_ID = None
```

### Example 3: Local Elasticsearch (Development)

```python
ES_ENDPOINT_URL = "http://localhost:9200"
ES_API_KEY = None
ES_USERNAME = None
ES_PASSWORD = None
ES_CLOUD_ID = None
```

### Example 4: Self-Managed with SSL

```python
ES_ENDPOINT_URL = "https://elasticsearch.mycompany.com:9200"
ES_API_KEY = "your-api-key-here"
ES_USERNAME = None
ES_PASSWORD = None
ES_CLOUD_ID = None
```

## Connection Methods Priority

The script now uses this priority order:

1. **Endpoint URL** (if `ES_ENDPOINT_URL` is set) ← **NEW DEFAULT**
2. **Cloud ID** (if `ES_CLOUD_ID` is set)
3. **Legacy Host/Port/Scheme** (if both above are None)

This means you can simply set `ES_ENDPOINT_URL` and the script will use it, ignoring the other methods.

## Finding Your Endpoint URL

### Elastic Cloud Console:

```
Deployment Overview → Elasticsearch → Copy endpoint

Example:
https://my-deployment.es.us-east-1.aws.elastic.cloud:9243
https://abc123.europe-west1.gcp.elastic.cloud:9243
https://xyz789.australiaeast.azure.elastic.cloud:9243
```

### Kibana Dev Tools:

The endpoint URL is shown in the Dev Tools console when you first open it.

### From Cloud ID (if you only have that):

Cloud ID format: `deployment-name:base64-encoded-data`

The endpoint URL is embedded in the base64 data, but it's easier to just copy it from the console!

## Troubleshooting

### Error: "Connection refused"

```
✗ Error connecting to Elasticsearch: Connection refused
```

**Solutions:**
1. Verify the endpoint URL is correct (check for typos)
2. Ensure the URL includes the correct port (usually 9243 for Cloud, 9200 for local)
3. Check if your Elasticsearch deployment is running
4. Verify network connectivity and firewall settings

### Error: "Authentication failed"

```
✗ Error connecting to Elasticsearch: Authentication failed
```

**Solutions:**
1. Check your API key is correct and hasn't expired
2. Verify username/password if not using API key
3. Ensure the API key has sufficient permissions
4. Try regenerating the API key in Kibana

### Error: "SSL certificate verification failed"

```
✗ Error connecting to Elasticsearch: SSL certificate verification failed
```

**Solutions:**
1. Ensure you're using `https://` for Cloud deployments
2. For self-managed clusters, verify SSL certificates are valid
3. For testing only, you can disable SSL verification (not recommended for production)

### Connection timeout

```
✗ Error connecting to Elasticsearch: Connection timeout
```

**Solutions:**
1. Increase `REQUEST_TIMEOUT` in the script (line 45)
2. Check your internet connection
3. Verify the endpoint URL is reachable from your network
4. Check if there are any proxy settings required

## Testing Your Connection

### Test 1: Basic Connection

```bash
curl -X GET "YOUR_ENDPOINT_URL" \
  -H "Authorization: ApiKey YOUR_API_KEY"
```

Expected: Elasticsearch version info

### Test 2: Cluster Health

```bash
curl -X GET "YOUR_ENDPOINT_URL/_cluster/health" \
  -H "Authorization: ApiKey YOUR_API_KEY"
```

Expected: Cluster health status (green/yellow/red)

### Test 3: List Indices

```bash
curl -X GET "YOUR_ENDPOINT_URL/_cat/indices?v" \
  -H "Authorization: ApiKey YOUR_API_KEY"
```

Expected: List of existing indices

### Test 4: Create Test Index

```bash
curl -X PUT "YOUR_ENDPOINT_URL/test-index" \
  -H "Authorization: ApiKey YOUR_API_KEY" \
  -H "Content-Type: application/json" \
  -d '{"settings": {"number_of_shards": 1}}'
```

Expected: `{"acknowledged": true}`

## Security Best Practices

1. **Use API Keys** - More secure than username/password, can be revoked easily
2. **Set Expiration** - Don't create permanent API keys
3. **Limit Permissions** - Create API keys with only required index permissions
4. **Use Environment Variables** - Don't hardcode credentials in scripts
5. **Rotate Keys Regularly** - Create new keys and delete old ones periodically
6. **Use HTTPS** - Always use secure connections for cloud deployments
7. **Keep Credentials Private** - Never commit API keys to Git

## Using Environment Variables (Advanced)

For better security, use environment variables:

```bash
# Set environment variables
export ES_ENDPOINT_URL="https://my-deployment.es.cloud:9243"
export ES_API_KEY="VnVhQ2ZHY0JDZGJrU..."

# Run the script
python3 upload_to_elasticsearch.py
```

Update the script to read from environment:

```python
import os

ES_ENDPOINT_URL = os.getenv('ES_ENDPOINT_URL')
ES_API_KEY = os.getenv('ES_API_KEY')
```

## Comparison: Endpoint URL vs Cloud ID

| Feature | Endpoint URL | Cloud ID |
|---------|--------------|----------|
| **Format** | `https://host:port` | `name:base64` |
| **Readability** | ✅ Clear, standard URL | ❌ Encoded string |
| **Portability** | ✅ Works everywhere | 🟡 Elastic Cloud only |
| **Testing** | ✅ Easy with curl | 🟡 Requires decoding |
| **Debugging** | ✅ Simple | 🟡 More complex |
| **Documentation** | ✅ Widely understood | 🟡 Elastic-specific |

## Migration from Cloud ID

If you're currently using Cloud ID, here's how to switch:

**Old configuration:**
```python
ES_CLOUD_ID = "my-deployment:dXMtZWFzdC0xLmF3cy5mb3VuZC5pbyQ..."
ES_API_KEY = "VnVhQ2ZHY0JDZGJrU..."
```

**New configuration:**
```python
ES_ENDPOINT_URL = "https://my-deployment-abc123.es.us-east-1.aws.elastic.cloud:9243"
ES_API_KEY = "VnVhQ2ZHY0JDZGJrU..."  # Same API key works!
ES_CLOUD_ID = None  # Not needed anymore
```

Both methods work with the same API key - no need to regenerate!

## Next Steps

Once connected:
1. ✅ Run the upload script to load your data
2. ✅ Open Kibana to explore the data
3. ✅ Create visualizations and dashboards
4. ✅ Set up alerts and monitoring
5. ✅ Build applications that query the data

## Support

- **Elasticsearch Docs**: https://www.elastic.co/guide/en/elasticsearch/reference/current/index.html
- **Python Client Docs**: https://elasticsearch-py.readthedocs.io/
- **Community Forum**: https://discuss.elastic.co/
- **Cloud Support**: Available in your Elastic Cloud console

---

**Updated:** The upload script now prioritizes Endpoint URL as the primary connection method for better clarity and ease of use!

