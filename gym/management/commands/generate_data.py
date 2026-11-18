from django.core.management.base import BaseCommand

from faker import Faker

from gym.models import Subscription


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])
        for _ in range(10):
            Subscription.objects.create(
                name=fake.name()
            )