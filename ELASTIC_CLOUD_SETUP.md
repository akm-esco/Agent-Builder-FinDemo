# Elastic Cloud Setup Guide

This guide walks you through setting up and uploading data to Elasticsearch Cloud.

## Step 1: Create an Elastic Cloud Account

1. Go to [https://cloud.elastic.co/registration](https://cloud.elastic.co/registration)
2. Sign up for a free trial (14 days, no credit card required)
3. Or sign in if you already have an account

## Step 2: Create a Deployment

1. Log in to [https://cloud.elastic.co](https://cloud.elastic.co)
2. Click **"Create deployment"**
3. Choose your options:
   - **Name**: e.g., "wealth-management-demo"
   - **Cloud provider**: AWS, GCP, or Azure
   - **Region**: Choose closest to you
   - **Version**: Latest (8.x recommended)
   - **Hardware profile**: General Purpose (default is fine)
4. Click **"Create deployment"**
5. **IMPORTANT**: Save the `elastic` user password shown on the next screen!

## Step 3: Get Your Connection Details

### Option A: Using Cloud ID + API Key (RECOMMENDED)

#### 3.1: Copy Your Cloud ID

1. Go to your deployment page
2. Click on your deployment name
3. Click **"Manage"** → **"Cloud ID"**
4. Copy the Cloud ID (looks like: `my-deployment:dXMtZWFzdC0xLmF3cy5mb3VuZC5pbyQ...`)

#### 3.2: Create an API Key

**Method 1: Using Kibana (Easiest)**

1. Click **"Open Kibana"** from your deployment
2. Log in with username `elastic` and the password you saved
3. Go to **Stack Management** (bottom left menu)
4. Click **Security** → **API Keys**
5. Click **"Create API key"**
6. Fill in:
   - **Name**: `upload-script`
   - **Restrict privileges**: Leave unchecked for now (full access)
   - **Expiration**: Set to your preference (e.g., 30 days)
7. Click **"Create API key"**
8. **IMPORTANT**: Copy the API key immediately (you can't see it again!)

**Method 2: Using Dev Tools Console**

1. Open Kibana → **Dev Tools** (left menu)
2. Run this command:
```json
POST /_security/api_key
{
  "name": "upload-script",
  "expiration": "30d",
  "role_descriptors": {
    "upload_role": {
      "cluster": ["monitor", "manage_index_templates"],
      "indices": [
        {
          "names": ["wealth-management-emails"],
          "privileges": ["all"]
        }
      ]
    }
  }
}
```
3. Copy the `encoded` value from the response

**Method 3: Using cURL**

```bash
# Replace with your deployment URL and password
curl -X POST "https://YOUR-DEPLOYMENT.es.io:9243/_security/api_key" \
  -u "elastic:YOUR_PASSWORD" \
  -H "Content-Type: application/json" \
  -d '{
    "name": "upload-script",
    "expiration": "30d"
  }'
```

### Option B: Using Username/Password

- **Username**: `elastic`
- **Password**: The password you saved when creating the deployment
- Note: API keys are more secure than passwords

## Step 4: Configure the Upload Script

Open `upload_to_elasticsearch.py` and update the configuration:

### For API Key Authentication (Recommended):

```python
# CONNECTION METHOD 1: Elasticsearch Cloud (RECOMMENDED)
ES_CLOUD_ID = "my-deployment:dXMtZWFzdC0xLmF3cy5mb3VuZC5pbyQ..."  # Your Cloud ID
ES_API_KEY = "VnVhQ2ZHY0JDZGJrU0FtaVl2UkJIUU..."  # Your API key

# Leave these as None
ES_HOST = None
ES_PORT = None
ES_USERNAME = None
ES_PASSWORD = None
```

### For Username/Password:

```python
ES_CLOUD_ID = "my-deployment:dXMtZWFzdC0xLmF3cy5mb3VuZC5pbyQ..."
ES_API_KEY = None

# Use credentials
ES_USERNAME = "elastic"
ES_PASSWORD = "your-saved-password"
```

## Step 5: Install Dependencies

```bash
pip install -r requirements.txt
```

## Step 6: Run the Upload Script

```bash
python3 upload_to_elasticsearch.py
```

You should see output like:
```
============================================================
ELASTICSEARCH BULK UPLOADER
Wealth Management Email Threads
============================================================

Configuration:
  Connection: Elastic Cloud (Cloud ID)
  Deployment: my-deployment
  Index name: wealth-management-emails
  Batch size: 500
  Request timeout: 60s
============================================================

[1/4] Connecting to Elasticsearch...
Connecting using Cloud ID...
✓ Successfully connected to Elasticsearch!
  Cluster: my-deployment
  Version: 8.11.0
  Connection: Elastic Cloud (Cloud ID)
  Authentication: API Key

[2/4] Creating/checking index...
✓ Created index 'wealth-management-emails' with mappings

[3/4] Counting documents in CSV...
✓ Found 10000 documents to upload

[4/4] Uploading documents...
  Uploaded 1000 documents...
  Uploaded 2000 documents...
  ...
  Uploaded 10000 documents...

✓ Upload complete!
```

## Step 7: Explore Your Data in Kibana

1. Go back to your Elastic Cloud console
2. Click **"Open Kibana"**
3. Log in (if not already)

### Create Data View (Index Pattern)

1. In Kibana, go to **Management** → **Stack Management**
2. Click **Kibana** → **Data Views**
3. Click **"Create data view"**
4. Enter:
   - **Name**: `Wealth Management Emails`
   - **Index pattern**: `wealth-management-emails`
   - **Timestamp field**: `date`
5. Click **"Save data view to Kibana"**

### Explore in Discover

1. Go to **Analytics** → **Discover**
2. Select your data view from the dropdown
3. You'll see all 10,000 email threads!
4. Try these searches:
   - `AAPL` - Find all threads mentioning Apple stock
   - `topic_type: "market_news"` - Filter by topic type
   - `industries_list: "Technology"` - Find tech industry threads

### Create Visualizations

1. Go to **Analytics** → **Dashboard**
2. Click **"Create dashboard"**
3. Click **"Create visualization"**

**Example 1: Top Assets Mentioned**
- Visualization type: **Vertical bar** or **Pie**
- Vertical field: Count
- Horizontal field: `assets_list` (Top 20 values)

**Example 2: Email Threads Over Time**
- Visualization type: **Area** or **Line**
- Horizontal axis: `date` (Date histogram)
- Vertical axis: Count

**Example 3: Topic Type Distribution**
- Visualization type: **Donut** or **Pie**
- Slice by: `topic_type`

**Example 4: Most Active Accounts**
- Visualization type: **Table**
- Rows: `account_id` (Top 50)
- Metrics: Count

## Step 8: Query Using Dev Tools

Go to **Dev Tools** in Kibana and try these queries:

### Search for specific stock mentions
```json
GET wealth-management-emails/_search
{
  "query": {
    "term": {
      "assets_list": "AAPL"
    }
  }
}
```

### Get top 10 most mentioned assets
```json
GET wealth-management-emails/_search
{
  "size": 0,
  "aggs": {
    "popular_assets": {
      "terms": {
        "field": "assets_list",
        "size": 10
      }
    }
  }
}
```

### Find threads about investing
```json
GET wealth-management-emails/_search
{
  "query": {
    "match": {
      "client_message": "should I invest"
    }
  }
}
```

### Get all threads for a specific account
```json
GET wealth-management-emails/_search
{
  "query": {
    "term": {
      "account_id": "ACC00001-5074"
    }
  }
}
```

### Complex query: Technology stocks mentioned in market news
```json
GET wealth-management-emails/_search
{
  "query": {
    "bool": {
      "must": [
        { "term": { "topic_type": "market_news" }},
        { "term": { "industries_list": "Technology" }}
      ]
    }
  }
}
```

## Troubleshooting

### Connection Failed

**Error**: `ConnectionError` or `TransportError`

**Solutions**:
1. Verify your Cloud ID is correct (copy/paste from deployment page)
2. Check your API key hasn't expired
3. Ensure your deployment is running (check Elastic Cloud console)
4. Try regenerating the API key

### Authentication Failed

**Error**: `AuthenticationException` or 401 error

**Solutions**:
1. Verify API key is correct (regenerate if needed)
2. Check username/password if not using API key
3. Ensure API key has proper permissions
4. Try using username/password instead of API key temporarily

### Timeout Errors

**Error**: `ConnectionTimeout`

**Solutions**:
1. Increase `REQUEST_TIMEOUT` in the script (e.g., to 120)
2. Reduce `BATCH_SIZE` (e.g., to 250)
3. Check your internet connection
4. Try uploading during off-peak hours

### Index Already Exists

The script will prompt you to delete and recreate or append to existing index.

To manually delete:
```json
DELETE wealth-management-emails
```

## API Key Best Practices

1. **Use API keys instead of passwords** - More secure and can be easily revoked
2. **Set expiration dates** - Don't create permanent keys
3. **Create keys with minimum required privileges** - Limit scope to specific indices
4. **Rotate keys regularly** - Create new keys and delete old ones
5. **Never commit keys to Git** - Use environment variables or config files
6. **Delete unused keys** - Clean up in Stack Management → API Keys

## Using Environment Variables (Advanced)

For better security, use environment variables instead of hardcoding credentials:

```python
import os

ES_CLOUD_ID = os.environ.get('ES_CLOUD_ID')
ES_API_KEY = os.environ.get('ES_API_KEY')
```

Then run:
```bash
export ES_CLOUD_ID="your-cloud-id"
export ES_API_KEY="your-api-key"
python3 upload_to_elasticsearch.py
```

Or create a `.env` file:
```bash
ES_CLOUD_ID=your-cloud-id
ES_API_KEY=your-api-key
```

Install python-dotenv:
```bash
pip install python-dotenv
```

Add to your script:
```python
from dotenv import load_dotenv
load_dotenv()
```

## Cost Considerations

- **Free Trial**: 14 days, full features
- **Pricing**: Based on GB of storage and data transfer
- **Free Tier**: Available on some cloud providers (limited resources)
- **Tip**: Delete test indices when done to save storage

To check deployment cost:
1. Go to your deployment in Elastic Cloud
2. Click **"Manage"** → **"Edit"**
3. Scroll down to see estimated monthly cost

## Next Steps

1. **Machine Learning**: Try anomaly detection on asset mentions
2. **Alerts**: Set up alerts for specific keywords or patterns
3. **Reporting**: Generate PDF reports from dashboards
4. **Integration**: Connect to your applications via API
5. **Advanced Queries**: Learn Elasticsearch Query DSL for complex searches

## Resources

- [Elastic Cloud Documentation](https://www.elastic.co/guide/en/cloud/current/index.html)
- [Elasticsearch Python Client](https://elasticsearch-py.readthedocs.io/)
- [Kibana Guide](https://www.elastic.co/guide/en/kibana/current/index.html)
- [Query DSL Reference](https://www.elastic.co/guide/en/elasticsearch/reference/current/query-dsl.html)
- [Elastic Community Forum](https://discuss.elastic.co/)

