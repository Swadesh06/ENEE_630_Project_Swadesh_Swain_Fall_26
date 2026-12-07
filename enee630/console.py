"""Plain terminal layout."""

WIDTH = 64
LABEL = 28


class Console:
    """Print aligned text and keep a copy for the summary file."""

    def __init__(self):
        self.lines = []

    def line(self, text=""):
        print(text, flush=True)
        self.lines.append(text)

    def heading(self, title):
        self.line()
        self.line(title)
        self.line("-" * WIDTH)

    def pair(self, label, value):
        self.line(f"{label:<{LABEL}}{value}")

    def table(self, header, rows):
        width = (WIDTH - LABEL) // (len(header) - 1)
        self.line()
        for cells in (header, *rows):
            self.line(f"{cells[0]:<{LABEL}}" + "".join(f"{c:>{width}}" for c in cells[1:]))
