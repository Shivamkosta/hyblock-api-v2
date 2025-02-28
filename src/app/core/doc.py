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
`https://api.hyblockcapital.com/v2`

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
"""
