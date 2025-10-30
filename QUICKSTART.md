# Quick Start Guide - Elastic Cloud Upload

Get your data into Elasticsearch Cloud in 5 minutes!

## Prerequisites

- Python 3.7+
- An Elastic Cloud account (free trial available)

## Step-by-Step

### 1. Install Dependencies (30 seconds)

```bash
pip install -r requirements.txt
```

### 2. Get Your Elastic Cloud Credentials (2 minutes)

#### Get Cloud ID:
1. Go to [https://cloud.elastic.co](https://cloud.elastic.co)
2. Click on your deployment name
3. Copy the **Cloud ID** (looks like: `my-deployment:dXMtZWFzdC0x...`)

#### Get API Key:
1. Click **"Open Kibana"** from your deployment
2. Login with `elastic` user
3. Go to **☰ Menu** → **Stack Management** → **Security** → **API Keys**
4. Click **"Create API key"**
5. Name it: `upload-script`
6. Click **"Create"** and copy the key

### 3. Configure Script (30 seconds)

Open `upload_to_elasticsearch.py` and update lines 21-22:

```python
ES_CLOUD_ID = "your-cloud-id-here"
ES_API_KEY = "your-api-key-here"
```

### 4. Generate Data (Optional - if not already generated)

**Basic generation (core fields only):**
```bash
python3 generate_10k_emails.py
```

**Or with enrichment fields for trend analysis:**
```bash
python3 generate_10k_emails.py --include-enrichment
```

> **Note:** By default, enrichment fields (like `topic_type`, `assets_mentioned`) are excluded. Use `--include-enrichment` if you need pre-tagged data.

### 5. Upload Data (2 minutes)

```bash
python3 upload_to_elasticsearch.py
```

Watch it upload 10,000 documents!

### 6. View in Kibana (30 seconds)

1. Go back to Kibana
2. Click **☰ Menu** → **Discover**
3. Create data view: `wealth-management-emails`
4. Explore your data!

## What You Get

✅ **10,000 realistic email threads** between advisors and clients
✅ **Linked to customer accounts** for relationship tracking
✅ **Searchable and analyzable** in Kibana
✅ **Ready for visualizations** and dashboards

## First Queries to Try

### In Kibana Dev Tools (☰ Menu → Dev Tools):

```json
# Find all mentions of Apple stock
GET wealth-management-emails/_search
{
  "query": { "term": { "assets_list": "AAPL" }}
}

# Most popular assets
GET wealth-management-emails/_search
{
  "size": 0,
  "aggs": {
    "top_assets": {
      "terms": { "field": "assets_list", "size": 10 }
    }
  }
}

# Search for investment questions
GET wealth-management-emails/_search
{
  "query": { "match": { "client_message": "should I invest" }}
}
```

## First Visualizations to Create

1. **Bar Chart**: Top 10 mentioned assets
   - Go to Dashboard → Create visualization
   - Type: Vertical bar
   - Horizontal: `assets_list` (Top 10)
   - Vertical: Count

2. **Pie Chart**: Topic distribution
   - Type: Pie
   - Slice by: `topic_type`

3. **Timeline**: Emails over time
   - Type: Line
   - Horizontal: `date` (Date histogram)
   - Vertical: Count

## Need Help?

- **Detailed Cloud setup**: See [ELASTIC_CLOUD_SETUP.md](ELASTIC_CLOUD_SETUP.md)
- **Full documentation**: See [README.md](README.md)
- **Can't connect?** Check your Cloud ID and API key are correct
- **Authentication error?** Regenerate your API key in Kibana

## Troubleshooting

**"Connection refused"**
- Verify your deployment is running in Elastic Cloud console
- Check Cloud ID is copied correctly (no extra spaces)

**"Authentication failed"**
- Regenerate API key in Kibana
- Make sure you copied the full API key value

**"Timeout"**
- Increase `REQUEST_TIMEOUT` in the script to 120
- Check your internet connection

## What's Next?

Once your data is uploaded:

1. **Create dashboards** - Visualize trends and patterns
2. **Set up alerts** - Get notified of important keywords
3. **Run aggregations** - Find common investment themes
4. **Machine learning** - Detect anomalies in client inquiries
5. **Build apps** - Query the data from your applications

Enjoy exploring your wealth management data in Elasticsearch!

