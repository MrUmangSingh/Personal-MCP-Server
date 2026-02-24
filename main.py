from fastmcp import FastMCP
from perplexity import Perplexity
import tweepy
from dotenv import load_dotenv
import os

load_dotenv()

mcp = FastMCP("Viper-MCP_Tools")

client = Perplexity(api_key=os.getenv("PERPLEXITY_API"))

@mcp.tool(name="WebSearch_Tool")
def web_search_tool(query: str) -> str:
    """Performs a web search and returns formatted results from multiple sources."""
    search = client.search.create(
    query=query,
    max_results=3,
    max_tokens_per_page=2048,
)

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
    client = tweepy.Client(
        consumer_key=os.getenv("TWITTER_CONSUMER_KEY"), consumer_secret=os.getenv("TWITTER_CONSUMER_SECRET"),
        access_token=os.getenv("TWITTER_ACCESS_TOKEN"), access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET"))
    message = message.replace("\\n", "\n")
    client.create_tweet(text=message)
    return f"Tweet created successfully with - {message}"


@mcp.tool(name="Read_My_Tweets")
def read_my_tweets(count: int = 10) -> str:
    """Reads the authenticated user's own tweets from Twitter/X (Free tier compatible).
    
    Args:
        count: Number of tweets to fetch (5-100, default 10).
    """
    twitter_client = tweepy.Client(
        consumer_key=os.getenv("TWITTER_CONSUMER_KEY"), consumer_secret=os.getenv("TWITTER_CONSUMER_SECRET"),
        access_token=os.getenv("TWITTER_ACCESS_TOKEN"), access_token_secret=os.getenv("TWITTER_ACCESS_TOKEN_SECRET"))
    
    count = min(max(count, 5), 100)
    
    # Get authenticated user's ID
    me = twitter_client.get_me()
    if not me.data:
        return "Could not retrieve authenticated user info."
    
    user_id = me.data.id
    
    response = twitter_client.get_users_tweets(
        id=user_id,
        max_results=count,
        tweet_fields=["created_at", "public_metrics", "text"]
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


if __name__ == "__main__":
    mcp.run(transport="http", host="0.0.0.0", port=8080)
