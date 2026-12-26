from flask import Flask, Response, send_from_directory, abort
from pathlib import Path
from xml.sax.saxutils import escape
import os

app = Flask(__name__)
BOOKS = Path("books")
BASE = os.environ.get("BASE_URL", "http://localhost:5000").rstrip("/")
TITLE = "Гибель единства"
AUTHOR = "Гай Хейли"

@app.get("/opds")
def opds():
    choices = [
        ("gibel-edinstva.epub", "application/epub+zip"),
        ("gibel-edinstva.fb2", "application/x-fictionbook+xml"),
        ("gibel-edinstva.fb2.zip", "application/zip"),
    ]
    entries = []
    for filename, mime in choices:
        if (BOOKS / filename).is_file():
            entries.append(
                '<entry><title>' + escape(TITLE) + '</title>'
                '<id>urn:uuid:gibel-edinstva</id>'
                '<updated>2026-12-27T00:00:00Z</updated>'
                '<author><name>' + escape(AUTHOR) + '</name></author>'
                '<content type="text">' + escape(TITLE + " - " + AUTHOR) + '</content>'
                '<link rel="http://opds-spec.org/acquisition" href="' +
                BASE + '/books/' + filename + '" type="' + mime + '"/></entry>'
            )
    if not entries:
        entries.append('<entry><title>Каталог готов - добавьте разрешённый файл книги</title>'
                       '<id>urn:uuid:empty</id><updated>2026-12-27T00:00:00Z</updated>'
                       '<content type="text">Поместите файл в папку books.</content></entry>')
    xml = ('<?xml version="1.0" encoding="utf-8"?>'
           '<feed xmlns="http://www.w3.org/2005/Atom">'
           '<id>urn:uuid:personal-knizhnik</id><title>Knizhnik - личный каталог</title>'
           '<updated>2026-12-27T00:00:00Z</updated>' + ''.join(entries) + '</feed>')
    return Response(xml, mimetype="application/atom+xml")

@app.get("/books/<path:name>")
def book(name):
    allowed = {"gibel-edinstva.epub", "gibel-edinstva.fb2", "gibel-edinstva.fb2.zip"}
    if name not in allowed or not (BOOKS / name).is_file():
        abort(404)
    return send_from_directory(BOOKS, name, as_attachment=True)

if __name__ == "__main__":
    BOOKS.mkdir(exist_ok=True)
    app.run(host="0.0.0.0", port=int(os.environ.get("PORT", "5000")))
