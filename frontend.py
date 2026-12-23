
import streamlit as st
import requests
import pandas as pd
import os

# Flask backend connection
BACKEND_URL = os.getenv(
    "BACKEND_URL",
    "http://127.0.0.1:5000"
)

# Page configuration
st.set_page_config(
    page_title="Library Management System",
    page_icon="📚",
    layout="wide"
)

# Custom CSS
st.markdown("""
<style>
    .main {
        background-color: #f5f7fb;
    }
    .block-container {
        padding-top: 2rem;
    }
    h1 {
        color: #243b64;
    }
    .stButton button {
        border-radius: 8px;
    }
</style>
""", unsafe_allow_html=True)


# Fetch all books
def get_books():
    try:
        response = requests.get(
            f"{BACKEND_URL}/books",
            timeout=5
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException:
        st.error("Cannot connect to Flask backend. Check whether it is running.")
        return []


# Sidebar navigation
st.sidebar.title("📚 My Library")
st.sidebar.write("Library Management System")

page = st.sidebar.radio(
    "Navigation",
    [
        "Dashboard",
        "Add Book",
        "View Books",
        "Search Books",
        "Manage Books"
    ]
)


# Dashboard
if page == "Dashboard":

    st.title("📚 Library Dashboard")
    st.write("Welcome to your Library Management System!")

    books = get_books()

    total = len(books)
    available = sum(
        1 for book in books
        if book["status"] == "Available"
    )
    issued = sum(
        1 for book in books
        if book["status"] == "Issued"
    )

    col1, col2, col3 = st.columns(3)

    col1.metric("Total Books", total)
    col2.metric("Available Books", available)
    col3.metric("Issued Books", issued)

    st.divider()

    st.subheader("Recently Added Books")

    if books:
        df = pd.DataFrame(books)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No books added yet. Start by adding a book!")


# Add Book
elif page == "Add Book":

    st.title("➕ Add New Book")
    st.write("Enter the book details below.")

    with st.form("add_book_form"):

        title = st.text_input("Book Title")
        author = st.text_input("Author Name")

        submitted = st.form_submit_button("Add Book")

        if submitted:

            if title.strip() and author.strip():

                try:
                    response = requests.post(
                        f"{BACKEND_URL}/books",
                        json={
                            "title": title,
                            "author": author
                        },
                        timeout=5
                    )

                    if response.ok:
                        st.success("Book added successfully! 🎉")
                    else:
                        st.error(response.json().get("error", "Unable to add book"))

                except requests.RequestException:
                    st.error("Flask backend is not responding.")

            else:
                st.warning("Please enter both title and author.")


# View Books
elif page == "View Books":

    st.title("📖 All Books")

    books = get_books()

    if books:
        df = pd.DataFrame(books)
        st.dataframe(df, use_container_width=True)
    else:
        st.info("No books available.")


# Search Books
elif page == "Search Books":

    st.title("🔍 Search Books")

    keyword = st.text_input(
        "Enter book title or author"
    )

    if keyword:

        try:
            response = requests.get(
                f"{BACKEND_URL}/search",
                params={"q": keyword},
                timeout=5
            )

            response.raise_for_status()
            results = response.json()

            if results:
                st.success(f"{len(results)} book(s) found")
                st.dataframe(
                    pd.DataFrame(results),
                    use_container_width=True
                )
            else:
                st.warning("No matching books found.")

        except requests.RequestException:
            st.error("Unable to search books.")


# Manage Books
elif page == "Manage Books":

    st.title("⚙️ Manage Books")

    books = get_books()

    if books:

        options = {
            f"{book['id']} - {book['title']}": book["id"]
            for book in books
        }

        selected = st.selectbox(
            "Select a book",
            list(options.keys())
        )

        book_id = options[selected]

        book = next(
            b for b in books
            if b["id"] == book_id
        )

        st.write(f"**Author:** {book['author']}")
        st.write(f"**Current Status:** {book['status']}")

        col1, col2, col3 = st.columns(3)

        with col1:
            if st.button("📤 Issue Book"):

                response = requests.put(
                    f"{BACKEND_URL}/issue/{book_id}",
                    timeout=5
                )

                if response.ok:
                    st.success("Book issued successfully!")
                    st.rerun()
                else:
                    st.error(response.json().get("error", "Unable to issue book"))

        with col2:
            if st.button("📥 Return Book"):

                response = requests.put(
                    f"{BACKEND_URL}/return/{book_id}",
                    timeout=5
                )

                if response.ok:
                    st.success("Book returned successfully!")
                    st.rerun()
                else:
                    st.error(response.json().get("error", "Unable to return book"))

        with col3:
            if st.button("🗑️ Delete Book"):

                response = requests.delete(
                    f"{BACKEND_URL}/books/{book_id}",
                    timeout=5
                )

                if response.ok:
                    st.success("Book deleted successfully!")
                    st.rerun()
                else:
                    st.error("Unable to delete book.")

    else:
        st.info("No books available to manage.")
