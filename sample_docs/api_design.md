# RESTful API Design

## What is REST?
REST (Representational State Transfer) is an architectural style for designing networked applications. It relies on a stateless, client-server protocol, almost always HTTP.

## Core Principles

### 1. Client-Server Architecture
The client and server are separate, allowing them to evolve independently. The client handles the user interface, while the server manages data storage and business logic.

### 2. Statelessness
Each request from client to server must contain all information needed to understand and process the request. The server doesn't store client context between requests.

### 3. Cacheability
Responses must define themselves as cacheable or non-cacheable to prevent clients from reusing stale data.

### 4. Uniform Interface
REST APIs should have a consistent, uniform interface that simplifies and decouples the architecture.

### 5. Layered System
A client cannot tell whether it's connected directly to the end server or an intermediary. This allows for load balancing and shared caches.

## HTTP Methods

### GET
Retrieve a resource:
```
GET /api/users/123
GET /api/products?category=electronics
```
- Should be idempotent (same result every time)
- Should not modify data
- Can be cached

### POST
Create a new resource:
```
POST /api/users
Body: {"name": "John", "email": "john@example.com"}
```
- Not idempotent
- Creates a new resource
- Returns 201 Created with location header

### PUT
Update a resource (complete replacement):
```
PUT /api/users/123
Body: {"name": "John Smith", "email": "john@example.com"}
```
- Should be idempotent
- Replaces entire resource
- Returns 200 OK or 204 No Content

### PATCH
Partial update of a resource:
```
PATCH /api/users/123
Body: {"email": "newemail@example.com"}
```
- Updates specific fields
- More efficient than PUT for small changes

### DELETE
Remove a resource:
```
DELETE /api/users/123
```
- Should be idempotent
- Returns 204 No Content or 200 OK

## HTTP Status Codes

### Success (2xx)
- **200 OK**: Request succeeded
- **201 Created**: Resource created successfully
- **204 No Content**: Success but no content to return

### Redirection (3xx)
- **301 Moved Permanently**: Resource permanently moved
- **304 Not Modified**: Cached version is still valid

### Client Errors (4xx)
- **400 Bad Request**: Invalid request syntax
- **401 Unauthorized**: Authentication required
- **403 Forbidden**: Authenticated but not authorized
- **404 Not Found**: Resource doesn't exist
- **409 Conflict**: Request conflicts with current state
- **422 Unprocessable Entity**: Validation error

### Server Errors (5xx)
- **500 Internal Server Error**: Generic server error
- **502 Bad Gateway**: Invalid response from upstream server
- **503 Service Unavailable**: Server temporarily unavailable

## API Design Best Practices

### Resource Naming
Use nouns, not verbs:
```
✅ Good:
GET /api/users
POST /api/orders
GET /api/products/123

❌ Bad:
GET /api/getUsers
POST /api/createOrder
GET /api/fetchProduct/123
```

### Use Plural Nouns
```
✅ /api/users
❌ /api/user
```

### Nested Resources
```
GET /api/users/123/orders
GET /api/companies/456/employees
```

### Filtering and Sorting
```
GET /api/products?category=electronics&sort=price&order=asc
GET /api/users?active=true&limit=10&offset=20
```

### Versioning
```
/api/v1/users
/api/v2/users
```

## Request and Response Format

### JSON Request Example
```json
POST /api/users
{
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "age": 28,
  "preferences": {
    "newsletter": true,
    "notifications": false
  }
}
```

### JSON Response Example
```json
HTTP/1.1 201 Created
Location: /api/users/789
{
  "id": 789,
  "name": "Alice Johnson",
  "email": "alice@example.com",
  "age": 28,
  "preferences": {
    "newsletter": true,
    "notifications": false
  },
  "created_at": "2024-01-15T10:30:00Z",
  "updated_at": "2024-01-15T10:30:00Z"
}
```

## Error Handling

### Consistent Error Format
```json
{
  "error": {
    "code": "VALIDATION_ERROR",
    "message": "Invalid email format",
    "details": [
      {
        "field": "email",
        "issue": "Must be a valid email address"
      }
    ]
  }
}
```

## Authentication

### API Keys
```
GET /api/data
Authorization: ApiKey YOUR_API_KEY
```

### Bearer Tokens (JWT)
```
GET /api/data
Authorization: Bearer eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...
```

### OAuth 2.0
Industry standard for authorization

## Rate Limiting
Protect your API from abuse:
```
HTTP/1.1 429 Too Many Requests
X-RateLimit-Limit: 1000
X-RateLimit-Remaining: 0
X-RateLimit-Reset: 1640000000
```

## Pagination

### Offset-based
```
GET /api/users?limit=20&offset=40
```

### Cursor-based
```
GET /api/users?cursor=abc123&limit=20
```

### Response with pagination
```json
{
  "data": [...],
  "pagination": {
    "total": 100,
    "limit": 20,
    "offset": 40,
    "next": "/api/users?limit=20&offset=60",
    "prev": "/api/users?limit=20&offset=20"
  }
}
```

## API Documentation
- Use OpenAPI/Swagger specifications
- Provide interactive documentation
- Include code examples in multiple languages
- Document all endpoints, parameters, and responses
- Explain authentication and rate limiting

## Testing REST APIs

### Using curl
```bash
curl -X GET "https://api.example.com/users/123" \
  -H "Authorization: Bearer token"

curl -X POST "https://api.example.com/users" \
  -H "Content-Type: application/json" \
  -d '{"name":"John","email":"john@example.com"}'
```

### Using Python requests
```python
import requests

# GET request
response = requests.get('https://api.example.com/users/123')
data = response.json()

# POST request
payload = {"name": "John", "email": "john@example.com"}
response = requests.post('https://api.example.com/users', json=payload)
```

## Security Best Practices
- Always use HTTPS
- Implement authentication and authorization
- Validate all input data
- Use rate limiting
- Implement CORS properly
- Don't expose sensitive data in URLs
- Log security events
- Keep dependencies updated
