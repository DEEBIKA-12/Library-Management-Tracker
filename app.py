
from flask import Flask, request, redirect

app = Flask(__name__)

books = []

@app.route("/", methods=["GET", "POST"])
def home():

    if request.method == "POST":
        title = request.form.get("title", "").strip()
        author = request.form.get("author", "").strip()

        if title and author:
            books.append({
                "title": title,
                "author": author,
                "status": "Available"
            })

        return redirect("/")

    search = request.args.get("search", "").strip().lower()

    filtered_books = [
        book for book in books
        if search in book["title"].lower()
    ]

    items = ""

    for i, book in enumerate(filtered_books):
        original_index = books.index(book)

        items += f"""
        <li>
            <b>{book['title']}</b> - {book['author']}
            <br>Status: {book['status']}

            <form method="post" action="/issue/{original_index}">
                <button>Issue Book</button>
            </form>

            <form method="post" action="/return/{original_index}">
                <button>Return Book</button>
            </form>
        </li>
        <br>
        """

    return f"""
    <html>
    <head>
        <title>Library Management Tracker</title>
    </head>

    <body style="font-family:Arial; margin:40px">

        <h1>Library Management Tracker</h1>

        <h2>Add New Book</h2>

        <form method="post">
            <input name="title" placeholder="Book Title" required>
            <input name="author" placeholder="Author Name" required>
            <button type="submit">Add Book</button>
        </form>

        <h2>Search Books</h2>

        <form method="get">
            <input name="search" placeholder="Search by title">
            <button type="submit">Search</button>
        </form>

        <h2>Book List</h2>

        <ul>{items}</ul>

        <p>Total Books: {len(books)}</p>

    </body>
    </html>
    """


@app.route("/issue/<int:index>", methods=["POST"])
def issue_book(index):

    if 0 <= index < len(books):
        books[index]["status"] = "Issued"

    return redirect("/")


@app.route("/return/<int:index>", methods=["POST"])
def return_book(index):

    if 0 <= index < len(books):
        books[index]["status"] = "Available"

    return redirect("/")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
