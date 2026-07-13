import asyncio

from config import MAX_CONCURRENT_DIARY_SCRAPES
from scraping import diaryScrape_rss


# Slice a shared RSS result down to entries unseen by one subscription
def entries_since(scrape_result, last_entry):
    if not scrape_result or not scrape_result[0]:
        return None

    columns = scrape_result[1:]
    film_titles = columns[0]
    try:
        end = film_titles.index(last_entry) if last_entry else len(film_titles)
    except ValueError:
        end = len(film_titles)

    if end == 0:
        return None

    return (True, *(column[:end] for column in columns))


# Fetch each unique profile once, with bounded parallelism
async def scrape_diary_profiles(profile_names):
    profile_names = list(profile_names)
    semaphore = asyncio.Semaphore(MAX_CONCURRENT_DIARY_SCRAPES)

    async def scrape(profile_name):
        async with semaphore:
            # Fetch the five newest entries once. Each subscription's marker is
            # applied later, allowing duplicate server rows to be out of sync.
            return await asyncio.to_thread(diaryScrape_rss, profile_name, None)

    results = await asyncio.gather(
        *(scrape(profile_name) for profile_name in profile_names),
        return_exceptions=True,
    )
    return dict(zip(profile_names, results))
