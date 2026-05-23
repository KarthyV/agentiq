# Logging in FastAPI & AgentIQ

## FastAPI's Built-in Logging

### 1. **Uvicorn Loggers** (Built-in)

FastAPI uses Uvicorn's logging system based on Python's standard `logging` module:

```python
import logging

# Available loggers
uvicorn_access = logging.getLogger("uvicorn.access")  # Request/response logs
uvicorn_error = logging.getLogger("uvicorn.error")    # Error logs
uvicorn_main = logging.getLogger("uvicorn")           # General logs
```

**Default Output:**
```
INFO:     127.0.0.1:52345 - "POST /auth/login HTTP/1.1" 200 OK
INFO:     127.0.0.1:52346 - "GET /research/history HTTP/1.1" 404 Not Found
```

### 2. **Configure Uvicorn Logging**

In `main.py`:
```python
import logging

# Disable Uvicorn's access logs (if too verbose)
logging.getLogger("uvicorn.access").disabled = True

# Or change log level
logging.getLogger("uvicorn").setLevel(logging.WARNING)
```

Or when running Uvicorn:
```bash
poetry run uvicorn app.main:app --log-level warning
```

---

## Our Custom Logging System

### 1. **Tagged Logs** (Custom)

We built a tagged logging system for business logic tracking:

```python
from app.core.logger import log_http, log_sql, log_agent, log_pinecone, log_stream

log_http("POST /auth/login - User logged in")
log_sql("Saving research to database | User ID: 123")
log_agent("researcher", "Starting research...")
log_pinecone("Found 5 results | Best score: 0.8")
log_stream("Executing agent graph...")
```

**Output:**
```
2026-05-17 18:57:47 INFO   [HTTP]              POST /auth/login - User logged in
2026-05-17 18:57:47 INFO   [SQL]               Saving research to database | User ID: 123
2026-05-17 18:57:47 INFO   [AGENT: researcher] Starting research...
2026-05-17 18:57:47 INFO   [PINECONE]          Found 5 results | Best score: 0.8
2026-05-17 18:57:47 INFO   [STREAM]            Executing agent graph...
```

### 2. **Automatic HTTP Logging** (Optional Middleware)

Automatically log all requests/responses with timing:

In `app/main.py`:
```python
from app.middleware import HTTPLoggingMiddleware

# Uncomment to enable automatic HTTP logging
app.add_middleware(HTTPLoggingMiddleware)
```

**Output:**
```
2026-05-17 18:57:47 INFO   [HTTP]   POST /research/query - Client: 127.0.0.1
2026-05-17 18:57:50 INFO   [HTTP]   POST /research/query - Status: 200 | Duration: 3254.12ms
```

---

## Comparison

| Feature | Built-in (Uvicorn) | Custom (AgentIQ) |
|---------|-------------------|------------------|
| **Request/Response** | ✅ Basic logs | ✅ With timing & tags |
| **Database Ops** | ❌ | ✅ `[SQL]` tag |
| **Agent Flow** | ❌ | ✅ `[AGENT: name]` tags |
| **Vector DB** | ❌ | ✅ `[PINECONE]` tag |
| **Streaming** | ❌ | ✅ `[STREAM]` tag |
| **Color Coding** | ❌ | ✅ Colors by tag |
| **Timestamps** | ❌ | ✅ Every log |
| **Business Logic** | ❌ | ✅ Detailed tracking |

---

## Recommended Configuration

### For **Development**:
```python
# app/main.py

# Enable custom HTTP middleware for detailed request logging
app.add_middleware(HTTPLoggingMiddleware)

# Keep Uvicorn access logs enabled
logging.getLogger("uvicorn.access").setLevel(logging.INFO)
```

### For **Production**:
```python
# app/main.py

# Disable middleware (already have manual log_http in routes)
# app.add_middleware(HTTPLoggingMiddleware)  # Commented out

# Reduce Uvicorn verbosity
logging.getLogger("uvicorn.access").setLevel(logging.WARNING)
```

---

## Log Levels

Control verbosity by log level:

```python
import logging
from app.core.logger import logger

# Set log level
logger.setLevel(logging.DEBUG)    # Most verbose
logger.setLevel(logging.INFO)     # Default (recommended)
logger.setLevel(logging.WARNING)  # Warnings & errors only
logger.setLevel(logging.ERROR)    # Errors only
```

---

## Examples

### Scenario 1: Debug a Slow Request
```
2026-05-17 18:57:47 INFO   [HTTP]              POST /research/query - Client: 127.0.0.1
2026-05-17 18:57:47 INFO   [STREAM]            Starting stream for query: '...'
2026-05-17 18:57:47 INFO   [AGENT: supervisor] Starting supervision...
2026-05-17 18:57:48 INFO   [AGENT: researcher] Searching web sources...
2026-05-17 18:57:50 INFO   [AGENT: web_search] Found 5 web results          ← 2 seconds
2026-05-17 18:57:50 INFO   [PINECONE]          Searching for: '...'
2026-05-17 18:57:51 INFO   [PINECONE]          Found 3 results               ← 1 second
2026-05-17 18:57:51 INFO   [AGENT: writer]     Writing report...
2026-05-17 18:57:58 INFO   [AGENT: writer]     Report completed              ← 7 seconds (LLM)
2026-05-17 18:58:00 INFO   [HTTP]              Status: 200 | Duration: 13254ms
```
**Insight:** Writer (LLM) took 7 seconds - most of the time

### Scenario 2: Database Error
```
2026-05-17 19:00:10 INFO   [SQL]   Saving research to database | User ID: 123
2026-05-17 19:00:10 ERROR  [SQL]   Error saving research: Connection timeout
2026-05-17 19:00:10 INFO   [HTTP]  POST /research/query - ERROR: Database error
```
**Insight:** Database connection issue - check connection pool

---

## Summary

**Answer to your question:**
- ✅ Yes, FastAPI has built-in logging via Uvicorn (Python's `logging` module)
- ✅ We built a **custom tagged logging system** on top for business logic
- ✅ Both can work together or separately
- ✅ Middleware option for automatic HTTP logging
- ✅ Custom tags make debugging multi-agent workflows much easier

**Current setup:**
- Manual `log_http()` calls in routes (precise control)
- Automatic agent/SQL/Pinecone logging (business logic)
- Optional middleware for automatic HTTP logging (can enable/disable)
