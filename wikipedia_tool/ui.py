from rich.console import Console
from rich.table import Table
from rich.panel import Panel
from rich.text import Text
from time import sleep

class UI:
    def __init__(self):
        self.console = Console()

    def animated_intro(self):
        """
        Displays an animated welcome message.
        """
        self.console.print("[bold green]Loading Wikipedia CLI Tool...[/bold green]", style="bold green")
        sleep(1)
        self.console.print("[bold cyan]Welcome to the Wikipedia CLI Tool![/bold cyan]\n", style="bold cyan")
        sleep(0.5)

    def display_table(self, title, columns, rows):
        """
        Displays data in a table format.
        """
        table = Table(title=title, title_style="bold magenta", border_style="bright_green")
        for col in columns:
            table.add_column(col, justify="left", style="cyan", header_style="bold yellow")
        for row in rows:
            table.add_row(*row)
        self.console.print(table)

    def display_panel(self, content, title):
        """
        Displays content in a panel.
        """
        self.console.print(
            Panel(
                content,
                title=title,
                title_align="center",
                style="green",
                border_style="bright_cyan",
            )
        )

    def print_message(self, message, style=""):
        self.console.print(message, style=style)

    def get_input(self, prompt):
        return self.console.input(prompt)

    def display_main_menu(self):
        menu = Panel(
            Text(
                "\n1. Search Articles\n2. Get Article Summary\n3. Get Article Links\n4. View Full Article\n5. Change Language\n6. Random Article\n7. View Bookmarks\n8. View History\n9. Recent Changes\n10. Exit",
                justify="center",
            ),
            title="Main Menu",
            title_align="center",
            border_style="bright_blue",
        )
        self.console.print(menu)
        return self.get_input("\nEnter your choice: ").strip()
