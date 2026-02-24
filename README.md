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

---

## ▲ Deploy to Vercel

Vercel supports Python serverless functions. Since FastMCP can expose an ASGI app via `mcp.http_app()`, you can deploy it as a Vercel serverless function.

### 1. Restructure for Vercel

Create an `api/` directory with an `index.py` file that exposes the ASGI app:

```
personal-mcp-server/
├── api/
│   └── index.py          ← Vercel serverless entry point
├── main.py               ← Local dev entry point (unchanged)
├── requirements.txt      ← Vercel uses this for dependencies
├── vercel.json           ← Vercel routing config
├── .env                  ← Local only (not deployed)
└── ...
```

### 2. Create `api/index.py`

```python
from fastmcp import FastMCP
from perplexity import Perplexity
import tweepy
import os

mcp = FastMCP("Viper-MCP_Tools")

client = Perplexity(api_key=os.getenv("PERPLEXITY_API"))


@mcp.tool(name="WebSearch_Tool")
def web_search_tool(query: str) -> str:
    """Performs a web search and returns formatted results from multiple sources."""
    search = client.search.create(query=query, max_results=3, max_tokens_per_page=2048)
    formatted_results = []
    for idx, result in enumerate(search.results, 1):
        result_text = f"{idx}. {result.title}\n"
        result_text += f"   URL: {result.url}\n"
        result_text += f"   Snippet: {result.snippet}\n"
        formatted_results.append(result_text)
    return "\n".join(formatted_results)


@mcp.tool(name="Make_Tweet")
def make_tweet(message: str) -> str:
    """Creates a tweet on twitter/X with the given message."""
    twitter_client = tweepy.Client(
        consumer_key=os.getenv("TWITTER_CONSUMER_KEY"),
        consumer_secret=os.getenv("TWITTER_CONSUMER_SECRET"),
        access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
        access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET"),
    )
    message = message.replace("\\n", "\n")
    twitter_client.create_tweet(text=message)
    return f"Tweet created successfully with - {message}"


@mcp.tool(name="Read_My_Tweets")
def read_my_tweets(count: int = 10) -> str:
    """Reads the authenticated user's own tweets from Twitter/X.

    Args:
        count: Number of tweets to fetch (5-100, default 10).
    """
    twitter_client = tweepy.Client(
        consumer_key=os.getenv("TWITTER_CONSUMER_KEY"),
        consumer_secret=os.getenv("TWITTER_CONSUMER_SECRET"),
        access_token=os.getenv("TWITTER_ACCESS_TOKEN"),
        access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET"),
    )
    count = min(max(count, 5), 100)
    me = twitter_client.get_me()
    if not me.data:
        return "Could not retrieve authenticated user info."
    response = twitter_client.get_users_tweets(
        id=me.data.id,
        max_results=count,
        tweet_fields=["created_at", "public_metrics", "text"],
    )
    if not response.data:
        return "No tweets found on your profile."
    formatted_tweets = []
    for idx, tweet in enumerate(response.data, 1):
        metrics = tweet.public_metrics or {}
        likes = metrics.get("like_count", 0)
        retweets = metrics.get("retweet_count", 0)
        replies = metrics.get("reply_count", 0)
        tweet_text = f"{idx}. {tweet.text}\n"
        tweet_text += f"    {likes}   {retweets}  {replies}"
        if tweet.created_at:
            tweet_text += f"  🕐 {tweet.created_at}"
        formatted_tweets.append(tweet_text)
    return "\n\n".join(formatted_tweets)


# Expose as ASGI app for Vercel
app = mcp.http_app()
```

### 3. Create `requirements.txt`

```txt
fastmcp>=3.0.2
perplexityai>=0.30.0
tweepy>=4.16.0
python-dotenv>=0.9.9
```

### 4. Create `vercel.json`

```json
{
  "builds": [
    {
      "src": "api/index.py",
      "use": "@vercel/python"
    }
  ],
  "routes": [
    {
      "src": "/(.*)",
      "dest": "api/index.py"
    }
  ]
}
```

### 5. Set environment variables on Vercel

Go to your Vercel project → **Settings** → **Environment Variables** and add all the keys from the [Environment Variables](#-environment-variables) table above.

### 6. Deploy

**Option A — Via Git (recommended):**

1. Push your code to GitHub / GitLab / Bitbucket.
2. Import the repository on [vercel.com/new](https://vercel.com/new).
3. Vercel will auto-detect the Python project and deploy it.
4. Every push to `main` will trigger a new deployment.

**Option B — Via Vercel CLI:**

```bash
npm i -g vercel
vercel login
vercel --prod
```

### 7. Connect your MCP client

After deployment, your MCP endpoint will be available at:

```
https://your-project.vercel.app/mcp
```

> **Note:** Vercel serverless functions are stateless and have a max execution time of 10s (Hobby) / 60s (Pro). Long-running tool calls may time out. For persistent or long-running workloads, consider deploying to a container platform like Railway, Render, or Google Cloud Run instead.

---

## 🛠️ Tech Stack

- **[FastMCP](https://gofastmcp.com/)** — Python framework for building MCP servers
- **[Perplexity AI](https://www.perplexity.ai/)** — Web search API
- **[Tweepy](https://www.tweepy.org/)** — Twitter/X API client
- **[uv](https://docs.astral.sh/uv/)** — Fast Python package manager

---

## 📄 License

MIT
