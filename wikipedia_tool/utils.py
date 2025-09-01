import os
import logging
from reportlab.lib.pagesizes import letter
from reportlab.pdfgen import canvas
from rich.console import Console

console = Console()

def save_to_pdf(title, content, filename):
    """
    Saves the provided content to a PDF file.
    """
    try:
        c = canvas.Canvas(filename, pagesize=letter)
        width, height = letter  # PDF page size

        # Title of the article
        c.setFont("Helvetica-Bold", 16)
        c.drawString(30, height - 40, f"{title}")

        # Font for the content
        c.setFont("Helvetica", 12)

        # Writing the content in the PDF
        text_object = c.beginText(30, height - 60)
        text_object.setFont("Helvetica", 12)
        text_object.setTextOrigin(30, height - 60)
        text_object.textLines(content)

        c.drawText(text_object)
        c.save()

        pdf_size = os.path.getsize(filename) / 1024  # Convert to KB
        console.print(f"[bold green]Saved as PDF:[/bold green] {filename} (Size: {pdf_size:.2f} KB)")
    except Exception as e:
        logging.error(f"Error saving PDF: {e}")
        console.print(":x: [bold red]Failed to save PDF.[/bold red]")
