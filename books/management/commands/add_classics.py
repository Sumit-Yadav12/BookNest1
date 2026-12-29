from django.core.management.base import BaseCommand
from books.models import Book, Category


class Command(BaseCommand):
    help = 'Add nine classics with demo stock and prices, leaving existing titles unchanged.'

    def handle(self, *args, **kwargs):
        books = [
            ('Pride and Prejudice', 'Jane Austen', 'Romance', 'Elizabeth Bennet reconsiders her first impression of Mr Darcy.'),
            ('Emma', 'Jane Austen', 'Romance', 'A confident matchmaker struggles to understand her own heart.'),
            ('The Time Machine', 'H. G. Wells', 'Classics', 'An inventor visits a distant future divided into two societies.'),
            ('The Secret Garden', 'Frances Hodgson Burnett', 'Classics', 'Mary finds a locked garden on the Yorkshire moors.'),
            ('Treasure Island', 'Robert Louis Stevenson', 'Classics', 'A map takes Jim Hawkins aboard a ship with a dangerous crew.'),
            ('The Jungle Book', 'Rudyard Kipling', 'Classics', 'Animal tales include the story of Mowgli and his wolf family.'),
            ('A Study in Scarlet', 'Arthur Conan Doyle', 'Classics', 'Dr Watson meets Sherlock Holmes as they investigate a London mystery.'),
            ('Little Women', 'Louisa May Alcott', 'Classics', 'Four sisters pursue different ambitions during the American Civil War.'),
            ('The Wonderful Wizard of Oz', 'L. Frank Baum', 'Classics', 'Dorothy sets out on the yellow brick road to find a way home.'),
        ]
        count = 0
        for i, (title, author, genre, description) in enumerate(books):
            if Book.objects.filter(title__iexact=title).exists():
                continue
            category, _ = Category.objects.get_or_create(name=genre)
            Book.objects.create(title=title, author=author, category=category, stock=10,
                                price=199 + 25 * (i % 4), description=description)
            count += 1
        self.stdout.write(f'Added {count} books.')
