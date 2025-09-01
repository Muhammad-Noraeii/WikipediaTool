import json
import os
from wikipedia_tool.api import Api
from wikipedia_tool.ui import UI
from wikipedia_tool.utils import save_to_pdf

class WikipediaTool:
    def __init__(self):
        self.ui = UI()
        self.api = Api()
        self.history = []
        self.bookmarks = self.load_bookmarks()
        self.last_search_results = []

    def load_bookmarks(self):
        if os.path.exists('bookmarks.json'):
            with open('bookmarks.json', 'r') as f:
                return json.load(f)
        return []

    def save_bookmarks(self):
        with open('bookmarks.json', 'w') as f:
            json.dump(self.bookmarks, f)

    def add_to_history(self, title):
        self.history.append(title)
        if len(self.history) > 10:
            self.history.pop(0)

    def run(self):
        self.ui.animated_intro()
        lang = self.ui.get_input("Enter language code (default: 'en'): ") or 'en'
        self.api.set_language(lang)

        while True:
            choice = self.ui.display_main_menu()
            self.handle_choice(choice)

    def handle_choice(self, choice):
        if choice == '1':
            self.search_articles()
        elif choice == '2':
            self.get_article_summary()
        elif choice == '3':
            self.get_article_links()
        elif choice == '4':
            self.get_full_article()
        elif choice == '5':
            self.change_language()
        elif choice == '6':
            self.get_random_article()
        elif choice == '7':
            self.view_bookmarks()
        elif choice == '8':
            self.view_history()
        elif choice == '9':
            self.get_recent_changes()
        elif choice == '10':
            self.save_bookmarks()
            self.ui.print_message("\n[bold green]Goodbye![/bold green]")
            exit()
        else:
            self.ui.print_message(":x: [bold red]Invalid choice! Please try again.[/bold red]")

    def search_articles(self):
        query = self.ui.get_input("\nEnter search query: ").strip()
        if not query:
            self.ui.print_message(":x: [bold red]Search query cannot be empty![/bold red]")
            return

        self.ui.print_message(f"\n[bold yellow]Searching for articles matching:[/bold yellow] '{query}' in '{self.api.lang}' Wikipedia...\n")
        results = self.api.search_articles(query)
        if results:
            self.last_search_results = results
            rows = [[str(i), result['title'], result['snippet'].replace('<span class="searchmatch">', '').replace('</span>', '')] for i, result in enumerate(results, 1)]
            self.ui.display_table("Search Results", ["#", "Title", "Snippet"], rows)
            self.handle_pdf_save("Search Results", "\n".join([f"{r[1]} - {r[2]}" for r in rows]), "search_results.pdf")
        else:
            self.ui.print_message(":x: [bold red]No results found![/bold red]")

    def get_article_summary(self):
        title = self.get_title_from_user()
        if not title:
            return

        self.ui.print_message(f"\n[bold yellow]Fetching summary for:[/bold yellow] '{title}'\n")
        article = self.api.get_article_summary(title)
        if article:
            self.ui.display_panel(article['extract'], article['title'])
            self.add_to_history(article['title'])
            self.handle_pdf_save(article['title'], article['extract'], f"{article['title']}_summary.pdf")
        else:
            self.ui.print_message(":x: [bold red]Summary not available for this article![/bold red]")

    def get_article_links(self):
        title = self.get_title_from_user()
        if not title:
            return

        self.ui.print_message(f"\n[bold yellow]Fetching links for:[/bold yellow] '{title}'\n")
        links = self.api.get_article_links(title)
        if links:
            rows = [[str(i), link['title']] for i, link in enumerate(links, 1)]
            self.ui.display_table(f"Links in {title}", ["#", "Link Title"], rows)
            self.add_to_history(title)
            self.handle_pdf_save(f"Links in {title}", "\n".join([r[1] for r in rows]), f"{title}_links.pdf")
        else:
            self.ui.print_message(":x: [bold red]No links available for this article![/bold red]")

    def get_full_article(self):
        title = self.get_title_from_user()
        if not title:
            return

        self.ui.print_message(f"\n[bold yellow]Fetching full article for:[/bold yellow] '{title}'\n")
        article = self.api.get_full_article(title)
        if article:
            self.ui.display_panel(article['extract'], article['title'])
            self.add_to_history(article['title'])
            self.handle_pdf_save(article['title'], article['extract'], f"{article['title']}_full_article.pdf")
        else:
            self.ui.print_message(":x: [bold red]Full article not available![/bold red]")

    def get_title_from_user(self):
        if self.last_search_results:
            choice = self.ui.get_input("\nEnter article number to select, or enter a title: ").strip()
            if choice.isdigit() and 1 <= int(choice) <= len(self.last_search_results):
                return self.last_search_results[int(choice) - 1]['title']
        return self.ui.get_input("\nEnter article title: ").strip()

    def change_language(self):
        lang = self.ui.get_input("\nEnter new language code (e.g., 'en', 'fr', 'de'): ").strip()
        if lang:
            self.api.set_language(lang)
        else:
            self.ui.print_message(":x: [bold red]Language code cannot be empty![/bold red]")

    def get_random_article(self):
        self.ui.print_message("\n[bold yellow]Fetching random article...[/bold yellow]")
        article = self.api.get_random_article()
        if article:
            self.get_article_summary(article['title'])
        else:
            self.ui.print_message(":x: [bold red]Unable to fetch random article.[/bold red]")

    def view_bookmarks(self):
        if self.bookmarks:
            rows = [[str(i), bookmark] for i, bookmark in enumerate(self.bookmarks, 1)]
            self.ui.display_table("Bookmarked Articles", ["#", "Title"], rows)
        else:
            self.ui.print_message(":x: [bold red]No bookmarks found![/bold red]")

    def view_history(self):
        if self.history:
            rows = [[str(i), article] for i, article in enumerate(self.history, 1)]
            self.ui.display_table("Article History", ["#", "Title"], rows)
        else:
            self.ui.print_message(":x: [bold red]No history found![/bold red]")

    def get_recent_changes(self):
        self.ui.print_message("\n[bold yellow]Fetching recent changes from Wikipedia...\n")
        changes = self.api.get_recent_changes()
        if changes:
            rows = []
            for change in changes:
                rows.append([
                    change.get('title', 'N/A'),
                    change.get('timestamp', 'N/A'),
                    change.get('user', 'N/A'),
                    change.get('comment', 'N/A'),
                    change.get('type', 'N/A')
                ])
            self.ui.display_table("Recent Changes", ["Title", "Timestamp", "User", "Comment", "Type"], rows)
        else:
            self.ui.print_message(":x: [bold red]Could not fetch recent changes.[/bold red]")

    def handle_pdf_save(self, title, content, filename):
        save_choice = self.ui.get_input("\nWould you like to save this as a PDF? (y/n): ").strip().lower()
        if save_choice == 'y':
            save_to_pdf(title, content, filename)

if __name__ == "__main__":
    tool = WikipediaTool()
    tool.run()
