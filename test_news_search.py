
import asyncio

from fake_news_detector.news_search import search_news


async def main():

    print("Searching Google News for Pakistan...\n")

    try:
        articles = await search_news(
            query="Pakistan",
            max_records=5,
            timespan="7d"
        )

        if not articles:
            print("No articles found.")
            return

        for number, article in enumerate(articles, start=1):

            print(f"\nARTICLE {number}")
            print("Title:", article["title"])
            print("Publisher:", article["source"])
            print("Date:", article["date"])
            print("URL:", article["url"])
            print("Description:", article["snippet"][:250])

        print("\nGOOGLE NEWS CONNECTION SUCCESSFUL!")

    except Exception as error:
        print("\nNEWS SEARCH FAILED!")
        print(error)


if __name__ == "__main__":
    asyncio.run(main())
