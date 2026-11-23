from django.core.management.base import BaseCommand
from django.contrib.auth.models import User
from transliterate import translit

from faker import Faker
import random
import re
from datetime import timezone
from tqdm import tqdm

from gym.models import Profile, Subscription, Option, OptionToSubscription, AppointmentCoach, AppointmentGroup, AppointmentToGroup


class Command(BaseCommand):
    def handle(self, *args, **options):
        fake = Faker(['ru_RU'])
        subscriptions = list(Subscription.objects.all())

        coaches = []
        for _ in range(20):
            fio = fake.name()
            fio_translited = translit(fio, 'ru', reversed=True).lower()
            fio_translited = re.sub("['-]","",fio_translited)
            fio_translited = fio_translited.replace(" ","_")

            username = f"coach_{fio_translited}"

            splitted_name = fio.split(" ")
            if len(splitted_name) != 3:
                continue
            first_name, last_name, _ = fio.split(" ")

            user = User.objects.create_user(
            username=username,
            email=f"{username}@yandex.ru",
            first_name = first_name,
            last_name = last_name,
            password = "123")

            user.profile.role = Profile.Role.coach
            user.profile.save()

            coaches.append(user)

        groups = []
        for _ in range(100):
             groups.append(AppointmentGroup.objects.create(
                    name = random.choice(['Йога', 'Пилатес', 'Кроссфит', 'Зумба', 'Стретчинг', 'Aэробика']),
                    capacity = random.randint(5,20),
                    type = random.choice(['Жирозжигающая', 'Силовая', 'Кардио', 'Растяжка', 'Функциональная']),
                    coach = random.choice(coaches),
                    data = fake.date_time_this_month(tzinfo=timezone.utc)
                ))

        clients = []
        for _ in tqdm(list(range(100))):
                fio = fake.name()
                fio_translited = translit(fio, 'ru', reversed=True).lower()
                fio_translited = re.sub("['-]","",fio_translited)
                fio_translited = fio_translited.replace(" ","_")
                
                username = f"client_{fio_translited}"
                
                splitted_name = fio.split(" ")
                if len(splitted_name) != 3:
                    continue
                first_name, last_name, _ = fio.split(" ")
                
                user = User.objects.create_user(
                    username=username,
                    email=f"{username}@yandex.ru",
                    first_name = first_name,
                    last_name = last_name,
                    password = "123")
                
                user.profile.role = Profile.Role.client
                user.profile.subscription = random.choice(subscriptions)
                user.profile.save()
                
                clients.append(user)


        for _ in tqdm(list(range(1000))):
                AppointmentCoach.objects.create(
                    coach=random.choice(coaches),
                    user = random.choice(clients),
                    data = fake.date_time_this_month(tzinfo=timezone.utc)
                )

                AppointmentToGroup.objects.create(
                    user = random.choice(clients),
                    group = random.choice(groups)
                )