
from flask import Flask, request, jsonify

app = Flask(__name__)

# Temporary book storage
books = []

# Generate unique book IDs
next_id = 1


# Home route
@app.route("/")
def home():
    return jsonify({
        "message": "Library Management Backend is running!"
    })


# Add a new book
@app.route("/books", methods=["POST"])
def add_book():
    global next_id

    data = request.get_json()

    title = data.get("title", "").strip()
    author = data.get("author", "").strip()

    if not title or not author:
        return jsonify({"error": "Title and author are required"}), 400

    book = {
        "id": next_id,
        "title": title,
        "author": author,
        "status": "Available"
    }

    books.append(book)
    next_id += 1

    return jsonify({
        "message": "Book added successfully",
        "book": book
    }), 201


# Display all books
@app.route("/books", methods=["GET"])
def get_books():
    return jsonify(books)


# Search books
@app.route("/search", methods=["GET"])
def search_books():
    keyword = request.args.get("q", "").lower()

    results = [
        book for book in books
        if keyword in book["title"].lower()
        or keyword in book["author"].lower()
    ]

    return jsonify(results)


# Issue a book
@app.route("/issue/<int:book_id>", methods=["PUT"])
def issue_book(book_id):

    for book in books:
        if book["id"] == book_id:

            if book["status"] == "Issued":
                return jsonify({"error": "Book is already issued"}), 400

            book["status"] = "Issued"

            return jsonify({
                "message": "Book issued successfully",
                "book": book
            })

    return jsonify({"error": "Book not found"}), 404


# Return a book
@app.route("/return/<int:book_id>", methods=["PUT"])
def return_book(book_id):

    for book in books:
        if book["id"] == book_id:

            if book["status"] == "Available":
                return jsonify({"error": "Book is already available"}), 400

            book["status"] = "Available"

            return jsonify({
                "message": "Book returned successfully",
                "book": book
            })

    return jsonify({"error": "Book not found"}), 404


# Delete a book
@app.route("/books/<int:book_id>", methods=["DELETE"])
def delete_book(book_id):

    for book in books:
        if book["id"] == book_id:
            books.remove(book)

            return jsonify({
                "message": "Book deleted successfully"
            })

    return jsonify({"error": "Book not found"}), 404


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=False)
