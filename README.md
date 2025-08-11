# Xcode26 Google Gemini Router

> **⚠️ Temporary Workaround for Xcode 26**  
> Xcode 26 currently lacks native support for Google's Gemini API. This utility serves as a temporary workaround to enable Gemini integration with Xcode 26. Once Apple adds native Gemini support to Xcode, this utility will no longer be necessary.

A FastAPI-based proxy server that routes requests to Google's Gemini API with bearer token authentication. This server acts as a middleware between Xcode 26 and Google's Generative AI services, providing a consistent authentication layer and handling SSL certificate issues in corporate environments.

## Features

- 🔐 **Bearer Token Authentication** - Secure API access with token-based authentication
- 🌐 **Corporate Network Support** - Handles SSL certificate issues in corporate environments
- 🔄 **Request Transformation** - Converts between different API formats (OpenAI-style to Gemini)
- 📡 **Multiple Endpoints** - Supports chat completions, embeddings, and model listing
- 🚀 **Streaming Support** - Real-time streaming responses for chat completions
- 🛡️ **CORS Enabled** - Cross-origin resource sharing support
- ⚡ **FastAPI Powered** - High-performance async API framework

## Supported Endpoints

| Endpoint               | Method | Description                  |
| ---------------------- | ------ | ---------------------------- |
| `/v1/models`           | GET    | List available Gemini models |
| `/v1/chat/completions` | POST   | Generate chat completions    |
| `/v1/embeddings`       | POST   | Generate text embeddings     |
| `/health`              | GET    | Health check endpoint        |

## Installation

### Prerequisites

- Python 3.8+
- Google Gemini API key

### Setup

1. **Clone the repository**

   ```bash
   git clone <repository-url>
   cd GoogleGeminiRouter
   ```

2. **Install dependencies**

   ```bash
   pip install -r requirements.txt
   ```

3. **Set up environment variables**

   Create a `.env` file in the project root:

   ```env
   GOOGLE_API_KEY=your-google-gemini-api-key-here
   GEMINI_MODEL=gemini-1.5-flash
   PORT=8787
   ```

## Usage

### Starting the Server

```bash
python3 server.py
```

The server will start on `http://localhost:8787` (or the port specified in your `.env` file).

### API Examples

#### 1. List Models

```bash
curl -H "Authorization: Bearer your-google-api-key" \
  http://localhost:8787/v1/models
```

#### 2. Chat Completions

```bash
curl -X POST \
  -H "Authorization: Bearer your-google-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "gemini-1.5-flash",
    "messages": [
      {
        "role": "user",
        "content": "Hello, how are you?"
      }
    ]
  }' \
  http://localhost:8787/v1/chat/completions
```

#### 3. Embeddings

```bash
curl -X POST \
  -H "Authorization: Bearer your-google-api-key" \
  -H "Content-Type: application/json" \
  -d '{
    "model": "models/embedding-001",
    "input": "Hello world"
  }' \
  http://localhost:8787/v1/embeddings
```

#### 4. Health Check

```bash
curl http://localhost:8787/health
```

### Xcode Integration

This server is designed to work with Xcode's AI coding assistant. Xcode sends requests in OpenAI-compatible format, which this server converts to Gemini's format.

Example Xcode request:

```json
{
  "model": "models/gemini-2.0-flash",
  "messages": [
    {
      "content": "You are a coding assistant...",
      "role": "system"
    },
    {
      "content": "hi hello",
      "role": "user"
    }
  ],
  "stream": true,
  "tools": []
}
```

## Configuration

### Environment Variables

| Variable         | Description                | Default            |
| ---------------- | -------------------------- | ------------------ |
| `GOOGLE_API_KEY` | Your Google Gemini API key | Required           |
| `GEMINI_MODEL`   | Default model to use       | `gemini-1.5-flash` |
| `PORT`           | Server port                | `8787`             |

### Authentication

The server uses bearer token authentication. Clients must include an `Authorization` header with their Google API key:

```
Authorization: Bearer your-google-api-key
```

## Request/Response Formats

### Chat Completions

**Request:**

```json
{
  "model": "gemini-1.5-flash",
  "messages": [
    {
      "role": "user",
      "content": "Hello"
    }
  ],
  "stream": false
}
```

**Response:**

```json
{
  "id": "chatcmpl-123",
  "object": "chat.completion",
  "created": 1677652288,
  "model": "gemini-1.5-flash",
  "choices": [
    {
      "index": 0,
      "message": {
        "role": "assistant",
        "content": "Hello! How can I help you today?"
      },
      "finish_reason": "stop"
    }
  ],
  "usage": {
    "prompt_tokens": 1,
    "completion_tokens": 8,
    "total_tokens": 9
  }
}
```

### Embeddings

**Request:**

```json
{
  "model": "models/embedding-001",
  "input": "Hello world"
}
```

**Response:**

```json
{
  "data": [
    {
      "embedding": [0.1, 0.2, 0.3, ...],
      "index": 0
    }
  ],
  "model": "models/embedding-001",
  "usage": {
    "prompt_tokens": 2,
    "total_tokens": 2
  }
}
```

## Error Handling

The server returns appropriate HTTP status codes:

- `200` - Success
- `401` - Unauthorized (invalid or missing API key)
- `500` - Internal server error (missing configuration, API errors)

## Development

### Project Structure

```
GoogleGeminiRouter/
├── server.py                                    # Main FastAPI application
├── requirements.txt                             # Python dependencies
├── README.md                                    # This file
├── .env                                         # Environment variables (create this)
├── GoogleGeminiRouter.postman_collection.json   # Postman collection
├── GoogleGeminiRouter.postman_environment.json  # Postman environment (local)
└── GoogleGeminiRouter.postman_environment_production.json  # Postman environment (production)
```

### Dependencies

- `fastapi` - Web framework
- `httpx` - HTTP client
- `python-dotenv` - Environment variable management
- `uvicorn` - ASGI server

### Running in Development

```bash
# Install dependencies
pip install -r requirements.txt

# Run with auto-reload
uvicorn server:app --reload --host 0.0.0.0 --port 8787

or
# Run server.py directly
python3 server.py
```

## Postman Collection

This project includes a complete Postman collection for testing all API endpoints with pre-configured requests and environment variables.

### 📥 Importing the Collection

#### Step 1: Import the Collection

1. Open Postman
2. Click the **"Import"** button in the top left
3. Select `GoogleGeminiRouter.postman_collection.json`
4. Click **"Import"**

#### Step 2: Import Environment Files

1. Import `GoogleGeminiRouter.postman_environment.json` for **local development**
2. Import `GoogleGeminiRouter.postman_environment_production.json` for **production testing**

#### Step 3: Configure Environment Variables

1. Select the appropriate environment from the dropdown (top right)
2. Update the `google_api_key` variable with your actual Google API key
3. Update the `base_url` if needed (default: `http://localhost:8787`)

### 🚀 Available Requests

The collection includes **6 pre-configured requests**:

| Request                            | Method | Endpoint               | Description                             |
| ---------------------------------- | ------ | ---------------------- | --------------------------------------- |
| **Health Check**                   | GET    | `/health`              | Verify server status and health         |
| **List Models**                    | GET    | `/v1/models`           | Get all available Gemini models         |
| **Chat Completions**               | POST   | `/v1/chat/completions` | Basic chat completion with user message |
| **Chat Completions (Xcode Style)** | POST   | `/v1/chat/completions` |

### 🔧 Environment Variables

| Variable         | Description          | Example                   | Type    |
| ---------------- | -------------------- | ------------------------- | ------- |
| `base_url`       | Server base URL      | `http://localhost:8787`   | Default |
| `google_api_key` | Your Google API key  | `AIzaSyC...`              | Secret  |
| `default_model`  | Default Gemini model | `gemini-1.5-flash`        | Default |
| `gemini_2_model` | Gemini 2.0 model     | `models/gemini-2.0-flash` | Default |

### 📋 Request Examples

#### Health Check

```bash
GET {{base_url}}/health
```

#### List Models

```bash
GET {{base_url}}/v1/models
Authorization: Bearer {{google_api_key}}
```

#### Chat Completions

```bash
POST {{base_url}}/v1/chat/completions
Authorization: Bearer {{google_api_key}}
Content-Type: application/json

{
  "model": "{{default_model}}",
  "messages": [
    {
      "role": "user",
      "content": "Hello, how are you?"
    }
  ],
  "stream": false
}
```

#### Xcode Style Chat

```bash
POST {{base_url}}/v1/chat/completions
Authorization: Bearer {{google_api_key}}
Content-Type: application/json

{
  "model": "{{gemini_2_model}}",
  "messages": [
    {
      "content": "You are a coding assistant...",
      "role": "system"
    },
    {
      "content": "Write a Hello World function in Swift",
      "role": "user"
    }
  ],
  "stream": true,
  "tools": []
}
```

### 🎯 Quick Start Guide

1. **Start the server**:

   ```bash
   python3 server.py
   ```

2. **Import Postman collection and environment**

3. **Set your Google API key** in the environment variables

4. **Test the Health Check** first to verify connectivity

5. **Run other requests** to test different endpoints

### 🔒 Security Notes

- The `google_api_key` variable is marked as **Secret** in Postman
- Never commit your actual API key to version control
- Use different API keys for local development and production
- The collection uses environment variables to keep sensitive data secure

### 🛠️ Troubleshooting

- **401 Unauthorized**: Check that your `google_api_key` is correct
- **Connection Error**: Verify the `base_url` and that the server is running
- **Import Issues**: Ensure you're using the latest version of Postman

## Troubleshooting

### SSL Certificate Issues

If you encounter SSL certificate errors in corporate environments, the server is configured to handle this with `verify=False` in the HTTP client.

### Authentication Errors

- Ensure your `GOOGLE_API_KEY` is valid and has the necessary permissions
- Check that the Authorization header is properly formatted: `Bearer your-key`

### Port Issues

- Change the `PORT` environment variable if port 8787 is already in use
- Ensure the port is not blocked by your firewall

## License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## Contributing

Contributions are welcome! Please feel free to submit a Pull Request. For major changes, please open an issue first to discuss what you would like to change.

### How to Contribute

1. Fork the repository
2. Create your feature branch (`git checkout -b feature/AmazingFeature`)
3. Commit your changes (`git commit -m 'Add some AmazingFeature'`)
4. Push to the branch (`git push origin feature/AmazingFeature`)
5. Open a Pull Request

### Code of Conduct

- Be respectful and inclusive
- Focus on the code and technical discussions
- Help others learn and grow
