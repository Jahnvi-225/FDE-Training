"""Sample documents for semantic search in book discovery and recommendations."""

from typing import Any

SAMPLE_DOCUMENTS: list[dict[str, Any]] = [
    {
        "content": "Can you recommend a fantasy book with magical worlds, dragons, and an exciting adventure?",
        "metadata": {"category": "book_recommendations", "source": "web"},
    },
    {
        "content": "I am looking for a beginner-friendly science fiction novel about space exploration and futuristic technology.",
        "metadata": {"category": "genre_discovery", "source": "mobile_app"},
    },
    {
        "content": "Who is the author of the Harry Potter series, and what other books has she written?",
        "metadata": {"category": "author_information", "source": "web"},
    },
    {
        "content": "Suggest some highly rated mystery novels with unexpected plot twists and detective investigations.",
        "metadata": {"category": "book_recommendations", "source": "web"},
    },
    {
        "content": "I enjoy romantic novels with emotional characters and happy endings. What should I read next?",
        "metadata": {"category": "reading_preferences", "source": "mobile_app"},
    },
    {
        "content": "Can you find books similar to The Silent Patient by Alex Michaelides?",
        "metadata": {"category": "similar_books", "source": "web"},
    },
    {
        "content": "I need a self-help book about building confidence, improving productivity, and developing better habits.",
        "metadata": {"category": "self_help", "source": "web"},
    },
    {
        "content": "Is Atomic Habits available in paperback, hardcover, or audiobook format?",
        "metadata": {"category": "book_availability", "source": "mobile_app"},
    },
    {
        "content": "What are readers saying about the latest novel by Colleen Hoover? I want to know whether it is worth reading.",
        "metadata": {"category": "book_reviews", "source": "web"},
    },
    {
        "content": "Recommend a short book that I can finish in one weekend. I prefer engaging stories with simple language.",
        "metadata": {"category": "reading_preferences", "source": "email"},
    },
    {
        "content": "I am searching for historical fiction set during World War II, preferably based on real events.",
        "metadata": {"category": "genre_discovery", "source": "web"},
    },
    {
        "content": "What is the reading order of the Percy Jackson book series? I want to start from the first book.",
        "metadata": {"category": "series_reading_order", "source": "mobile_app"},
    },
    {
        "content": "Find books written by Agatha Christie that feature Hercule Poirot as the main detective.",
        "metadata": {"category": "author_information", "source": "web"},
    },
    {
        "content": "I want to buy a gift for someone who loves psychology, philosophy, and understanding human behavior.",
        "metadata": {"category": "gift_recommendations", "source": "email"},
    },
    {
        "content": "Are there any free legal websites where I can read classic novels such as Pride and Prejudice?",
        "metadata": {"category": "ebook_resources", "source": "web"},
    },
    {
        "content": "Recommend a motivational book for someone going through a career change and looking for a fresh start.",
        "metadata": {"category": "self_help", "source": "mobile_app"},
    },
    {
        "content": "I read The Hobbit and loved it. Suggest another adventure book with a similar atmosphere and imaginative world.",
        "metadata": {"category": "similar_books", "source": "web"},
    },
    {
        "content": "Can I reserve a book that is currently unavailable at my local library? I would like to know when it becomes available.",
        "metadata": {"category": "book_availability", "source": "email"},
    },
    {
        "content": "Which books are best for learning Python programming from scratch, with practical examples and exercises?",
        "metadata": {"category": "educational_books", "source": "web"},
    },
        {
        "content": "Recommend a collection of classic literature books that are suitable for beginners and easy to understand.",
        "metadata": {"category": "classic_literature", "source": "web"},
    },
    {
        "content": "I am looking for a book about personal finance that explains budgeting, saving money, and investing for beginners.",
        "metadata": {"category": "financial_books", "source": "mobile_app"},
    },
    {
        "content": "Suggest a thrilling horror novel with a mysterious setting, supernatural events, and a suspenseful storyline.",
        "metadata": {"category": "genre_discovery", "source": "web"},
    },
    {
        "content": "What books are included in the Sherlock Holmes collection, and which one should I read first?",
        "metadata": {"category": "series_reading_order", "source": "web"},
    },
    {
        "content": "I want to read biographies of successful entrepreneurs who built their businesses from scratch.",
        "metadata": {"category": "biographies", "source": "mobile_app"},
    },
    {
        "content": "Can you recommend a children's book that teaches kindness, friendship, and sharing through an engaging story?",
        "metadata": {"category": "children_books", "source": "web"},
    },
    {
        "content": "I am interested in books about artificial intelligence, machine learning, and how technology is changing the world.",
        "metadata": {"category": "technology_books", "source": "web"},
    },
    {
        "content": "Suggest a poetry collection with beautiful language and meaningful themes about love, life, and nature.",
        "metadata": {"category": "poetry", "source": "mobile_app"},
    },
    {
        "content": "Which books are recommended for preparing for competitive exams and improving general knowledge?",
        "metadata": {"category": "educational_books", "source": "web"},
    },
    {
        "content": "I am looking for a travel book that explores different cultures, destinations, and exciting journeys around the world.",
        "metadata": {"category": "travel_books", "source": "email"},
    },
    {
        "content": "Recommend a book about emotional intelligence that can help me understand emotions and improve relationships.",
        "metadata": {"category": "self_help", "source": "mobile_app"},
    },
]