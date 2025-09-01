import requests
from rich.console import Console

console = Console()

class Api:
    def __init__(self, lang='en', cache=None):
        self.lang = lang
        self.base_url = f"https://{self.lang}.wikipedia.org/w/api.php"
        self.cache = cache if cache is not None else {}
        self.headers = {
            'User-Agent': 'WikipediaTool/1.0 (https://github.com/Muhammad-Noraeii/WikipediaTool; noreply@example.com)'
        }

    def _get_data(self, params, retries=3, timeout=10):
        params['format'] = 'json'

        # Generate a cache key from the params
        cache_key = self.lang + str(sorted(params.items()))
        if cache_key in self.cache:
            console.print("[bold green]Returning cached data...[/bold green]")
            return self.cache[cache_key]

        for attempt in range(1, retries + 1):
            try:
                response = requests.get(self.base_url, params=params, headers=self.headers, timeout=timeout)
                response.raise_for_status()
                data = response.json()
                self.cache[cache_key] = data  # Cache the successful response
                return data
            except requests.Timeout:
                console.print(f":warning: [yellow]Attempt {attempt}/{retries} timed out.[/yellow]")
            except requests.ConnectionError:
                console.print(f":warning: [yellow]Attempt {attempt}/{retries} failed due to connection error.[/yellow]")
            except requests.RequestException as e:
                console.print(f":warning: [yellow]Attempt {attempt}/{retries} failed: {e}[/yellow]")

        console.print(":x: [bold red]Error: Unable to fetch data after multiple attempts.[/bold red]")
        return None

    def search_articles(self, query):
        params = {'action': 'query', 'list': 'search', 'srsearch': query}
        data = self._get_data(params)
        if data and 'query' in data and data['query']['search']:
            return data['query']['search']
        return []

    def get_article_summary(self, title):
        params = {'action': 'query', 'prop': 'extracts', 'exintro': True, 'explaintext': True, 'titles': title}
        data = self._get_data(params)
        if data and 'query' in data:
            pages = data['query']['pages']
            for page in pages.values():
                if 'extract' in page:
                    return page
        return None

    def get_article_links(self, title):
        params = {'action': 'query', 'prop': 'links', 'titles': title, 'pllimit': 'max'}
        data = self._get_data(params)
        if data and 'query' in data:
            pages = data['query']['pages']
            for page in pages.values():
                if 'links' in page:
                    return page['links']
        return []

    def get_full_article(self, title):
        params = {'action': 'query', 'prop': 'extracts', 'explaintext': True, 'titles': title}
        data = self._get_data(params)
        if data and 'query' in data:
            pages = data['query']['pages']
            for page in pages.values():
                if 'extract' in page:
                    return page
        return None

    def get_random_article(self):
        params = {"action": "query", "list": "random", "rnnamespace": 0, "rnlimit": 1}
        data = self._get_data(params)
        if data and 'query' in data and 'random' in data['query']:
            return data['query']['random'][0]
        return None

    def get_recent_changes(self):
        params = {
            "action": "query",
            "list": "recentchanges",
            "rclimit": "10",
            "rcprop": "title|timestamp|user|comment|flags",
            "rctype": "edit|new|log",
        }
        data = self._get_data(params)
        if data and 'query' in data and 'recentchanges' in data['query']:
            return data['query']['recentchanges']
        return []

    def set_language(self, lang):
        self.lang = lang
        self.base_url = f"https://{self.lang}.wikipedia.org/w/api.php"
        self.cache.clear() # Clear cache when language changes
        console.print(f":white_check_mark: [bold green]Language changed to:[/bold green] '{lang}'")
