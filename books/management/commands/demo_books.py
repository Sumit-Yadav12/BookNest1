from django.core.management.base import BaseCommand
from books.models import Book, Category


class Command(BaseCommand):
    help = 'Add six example books to an empty catalogue.'

    def handle(self, *args, **kwargs):
        if Book.objects.exists():
            self.stdout.write('Existing catalogue kept unchanged.')
            return
        data = [
            ('Agentic Design Patterns', 'Antonio Gulli', 'Technology', 'agentic', 599, 'Explore the building blocks of intelligent agents, from planning to tool use.'),
            ('The Goal', 'Elle Kennedy', 'Romance', 'goal', 349, 'A college romance about ambition, unexpected choices and starting a family.'),
            ('Letting Go', 'David R. Hawkins', 'Self-help', 'letting_go', 299, 'A guide to recognising emotions and practising acceptance.'),
            ('Mastering the Trade', 'John F. Carter', 'Business', 'mastering_the_trade', 549, 'A practical look at trading setups, market psychology and discipline.'),
            ("Silman’s Complete Endgame Course", 'Jeremy Silman', 'Chess', 'silman_endgame', 499, 'Study chess endgames in stages, from basic mates to complex positions.'),
            ('Unscripted', 'MJ DeMarco', 'Business', 'unscripted', 399, 'A fresh look at entrepreneurship and the choices behind independent work.'),
        ]
        for title, author, genre, image, price, description in data:
            category, _ = Category.objects.get_or_create(name=genre)
            Book.objects.create(title=title, author=author, category=category,
                                images=f'books/{image}.jpg', price=price, stock=8,
                                description=description, is_bestseller=price in (299, 599))
