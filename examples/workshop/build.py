from pathlib import Path

page = (
    Path("dashboard.html")
    .read_text()
    .replace("DATA_HERE", Path("data.json").read_text())
)
Path("distributions.html").write_text(page)
