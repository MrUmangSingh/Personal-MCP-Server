# 🐍 Personal MCP Server

A lightweight [Model Context Protocol (MCP)](https://modelcontextprotocol.io/) server built with **[FastMCP](https://gofastmcp.com/)** that exposes personal productivity tools as MCP-compatible endpoints.

## ✨ Features

| Tool | Description |
|------|-------------|
| 🔍 **WebSearch_Tool** | Query the web via the Perplexity API and get formatted, multi-source results |
| 🐦 **Make_Tweet** | Post tweets to Twitter/X using the authenticated account |
| 📖 **Read_My_Tweets** | Fetch your recent tweets with engagement metrics (likes, retweets, replies) |

---

## 📋 Prerequisites

- **Python 3.11+**
- **[uv](https://docs.astral.sh/uv/)** (recommended) or pip
- API keys for the services you want to use (see [Environment Variables](#-environment-variables))

---

## 🚀 Local Setup

### 1. Clone the repository

```bash
git clone https://github.com/<your-username>/personal-mcp-server.git
cd personal-mcp-server
```

### 2. Create a virtual environment & install dependencies

**Using uv (recommended):**

```bash
uv sync
```

**Using pip:**

```bash
python -m venv .venv
# Windows
.venv\Scripts\activate
# macOS/Linux
source .venv/bin/activate

pip install -r requirements.txt
```

### 3. Configure environment variables

Create a `.env` file in the project root:

```env
# Perplexity API
PERPLEXITY_API=your_perplexity_api_key

# Twitter/X API (OAuth 1.0a)
TWITTER_CONSUMER_KEY=your_consumer_key
TWITTER_CONSUMER_SECRET=your_consumer_secret
TWITTER_ACCESS_TOKEN=your_access_token
TWITTER_ACCESS_TOKEN_SECRET=your_access_token_secret
```

### 4. Run the server

```bash
python main.py
```

The MCP server will start on `http://0.0.0.0:8080`. The MCP endpoint is available at:

```
http://localhost:8080/mcp
```

---

## 🔑 Environment Variables

| Variable | Required | Description |
|----------|----------|-------------|
| `PERPLEXITY_API` | Yes | API key from [Perplexity AI](https://www.perplexity.ai/) |
| `TWITTER_CONSUMER_KEY` | Yes | Twitter API OAuth 1.0a consumer key |
| `TWITTER_CONSUMER_SECRET` | Yes | Twitter API OAuth 1.0a consumer secret |
| `TWITTER_ACCESS_TOKEN` | Yes | Twitter API OAuth 1.0a access token |
| `TWITTER_ACCESS_TOKEN_SECRET` | Yes | Twitter API OAuth 1.0a access token secret |

---

## 🔗 Connecting to an MCP Client

Once the server is running, you can connect any MCP-compatible client (e.g., Claude Desktop, Cursor, or a custom client) by pointing it to:

```
http://localhost:8080/mcp
```



## 🛠️ Tech Stack

- **[FastMCP](https://gofastmcp.com/)** — Python framework for building MCP servers
- **[Perplexity AI](https://www.perplexity.ai/)** — Web search API
- **[Tweepy](https://www.tweepy.org/)** — Twitter/X API client
- **[uv](https://docs.astral.sh/uv/)** — Fast Python package manager

---

## 📄 License

MIT
