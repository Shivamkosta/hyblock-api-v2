description = """
# 📌 Hyblock API Overview

Welcome to the **Hyblock API**! This API provides access to advanced market analytics, order flow data, and historical trading insights.

---

## 📖 Introduction
Hyblock API is designed for **high-performance data retrieval**, offering seamless integration with trading and analytics platforms.

- 🔥 **High-Frequency Data Access**
- 🚀 **Low-Latency Performance**
- 🔑 **Secure Authentication via OAuth2**
- 📊 **Comprehensive Market Insights**

---

## ⚡ Getting Started
To begin using the API, follow these steps:

1. **Register for API access** to obtain your `client_id` and `client_secret`.
2. **Authenticate using OAuth2** (details below).
3. **Use RESTful endpoints** to fetch market data and analytics.

📌 **Base URL:**
{settings.base_url}

---

## 🔐 Authentication (OAuth2)
Hyblock API follows the **OAuth2 Client Credentials Flow** for secure authentication.

### **🔑 Requesting an Access Token**
To obtain an access token, send a **POST request** to:

📌 **Endpoint:** `https://auth-api.hyblockcapital.com/oauth2/token`

#### **🔹 Request Headers:**
```http
Content-Type: application/x-www-form-urlencoded
```
#### **🔹 Request Body:**
```json
{
    "grant_type": "client_credentials",  // Constant
    "client_id": "<your-client-id>",
    "client_secret": "<your-client-secret>"
}
```
#### **🔹 Response Example:**
```json
{
    "access_token": "your-access-token",
    "token_type": "Bearer",
    "expires_in": 86400
}
```
 **📝 Note:** Tokens expire every **86400 seconds (1 day)**. Ensure you refresh tokens periodically.

## ⏳ Rate Limits

To ensure fair usage and system stability, Hyblock API enforces rate limits on all endpoints.

### **📏 Limit**
- **600 requests per minute** (applies across all endpoints).

### **📊 Rate Limit Headers**
Every API response includes rate limit details in the headers:

| Header                  | Description                                      |
|-------------------------|--------------------------------------------------|
| `x-ratelimit-limit`     | Maximum number of requests allowed per minute.  |
| `x-ratelimit-remaining` | Requests remaining in the current window.       |
| `x-ratelimit-reset`     | Timestamp (in seconds) when the limit resets.   |

### **⚠️ Error Response (429 Too Many Requests)**
If the rate limit is exceeded, the API returns:

```json
{
    "error_code": "TOO_MANY_REQUEST",
    "message": "TOO MANY REQUEST"
}
```
**📝 Note:** To avoid hitting rate limits, implement **exponential backoff** and monitor response headers.

# API Integration

### Note:

- 🔐 *You need client id, client secret and API key in order to access the APIs.*
- 🔑 *This follows OAuth2.0 authorization flow.*
- ⏳ *Access token expires in 1 day.*

### Steps 1: 🔑 Get your access token from https://auth-api.dev.hyblockcapital.com/oauth2/token
- Request type is POST
- Request path: '/'
- Send the below request body:
    - `grant_type`: `"client_credentials"` _(this is constant)_
    - `client_id`: `"<your-client-id>"`
    - `client_secret`: `"<your-client-secret>"`
- Send this request header:
    - `Content-Type`: `"application/x-www-form-urlencoded" //it is constant`

### Steps 2: 🌐 Hit your API with url https://api1.dev.hyblockcapital.com/v1
- Request type is GET
- Request path: '/bidAsk'
- send following data as query parameter:
```json
{
    "coin": "BTC",
    "timeframe": "1m",
    "exchange": "Binance",
    "limit": 5
}
```
---
## Python Code Snippet
```python
import requests
client_id = <your client id>
client_secret = <your client secret>
api_key = <your API Key>
grant_type = "client_credentials" #this is constant
amazon_auth_url = 'https://auth-api.dev.hyblockcapital.com/oauth2/token'
auth_data = {
     "grant_type": grant_type,
     "client_id": client_id,
     "client_secret": client_secret,
}

def update_access_token():
       auth_response = requests.post(
         amazon_auth_url, data=auth_data, headers={'Content-Type': "application/x-www-form-urlencoded"})
       return auth_response.json()

def get_data(path, base_url, query_params):
       auth_response_json = update_access_token()
       auth_token_header = {
         "Authorization": "Bearer %s" % auth_response_json["access_token"],
         "x-api-key": api_key
       }

       url = base_url + path
       response = requests.get(url, params=query_params, headers=auth_token_header)
       print(response.json())
       return response.json()

base_url = 'https://api1.dev.hyblockcapital.com/v1'
orderbook_path = '/bidAsk'

query = {
    "timeframe": "1m",
    "coin": "BTC",
    "exchange": "Binance",
    "limit": 5
}

get_data(orderbook_path, base_url, query)
```
---

## JavaScript(Node Js) Code Snippet
```javascript
const axios = require('axios')
const client_id = <your client id>
const client_secret = <your client secret>
const api_key = <your api key>
const grant_type = "client_credentials" //this is constant
const amazon_auth_url = 'https://auth-api.dev.hyblockcapital.com/oauth2/token'

async function get_access_token() {
       const auth_data = {
         "grant_type": grant_type,
         "client_id": client_id,
         "client_secret": client_secret,
       }
       const response = await axios({ method: 'post', url: amazon_auth_url, data: auth_data, headers: { "Content-Type": "application/x-www-form-urlencoded" }})
       return response.data
}

const getData = async (path, base_url, queries) => {
       let auth_response_json = await get_access_token()
       const url = base_url + path
       const response = await axios({
         method: "get",
         url: url,
         params: queries,
         headers: {
           "Authorization": "Bearer %s" % auth_response_json["access_token"],
           "x-api-key": api_key
         }
})
console.log(response.data)
}

const base_url = "https://api1.dev.hyblockcapital.com/v1"
const orderbook_path = "/bidAsk"
const query = {
   "coin": "BTC",
   "timeframe": "1m",
   "exchange": "Binance",
   "limit": 5
}

getData(orderbook_path, base_url, query);
```
---
"""
