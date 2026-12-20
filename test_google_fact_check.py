
import asyncio

from fake_news_detector.google_fact_check import search_fact_checks


async def main():

    print("\nGOOGLE FACT CHECK MODULE TEST")
    print("=" * 45)

    query = "COVID-19 vaccines and cancer risk"

    print("Searching for:", query)
    print("\nSearching Google Fact Check database...\n")

    try:
        results = await search_fact_checks(
            query=query,
            page_size=5
        )

        if not results:
            print("No previously published fact-checks found.")
            return

        print("FACT-CHECK RESULTS FOUND:", len(results))
        print("=" * 45)

        for number, result in enumerate(results, start=1):

            print(f"\nRESULT {number}")
            print("-" * 35)

            print("Claim:", result["claim"])
            print("Rating:", result["rating"])
            print("Publisher:", result["publisher"])
            print("Review title:", result["review_title"])
            print("Review date:", result["review_date"])
            print("URL:", result["url"])

        print("\nGOOGLE FACT CHECK MODULE WORKING!")

    except Exception as error:
        print("\nTEST FAILED!")
        print("Error:", error)


if __name__ == "__main__":
    asyncio.run(main())
