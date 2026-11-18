

from django.db import models
from django.db.models.signals import post_save
from django.dispatch import receiver
from django.contrib.auth.models import User


class Profile(models.Model):
    class Role(models.IntegerChoices):
        undefined = 0
        client = 1
        coach = 2

    user = models.OneToOneField("auth.User", on_delete=models.CASCADE, null=True, blank=True)
    role = models.IntegerField("Роль", choices=Role, default=Role.undefined)
    subscription = models.ForeignKey("Subscription", on_delete=models.SET_NULL, null=True, blank=True, verbose_name="Абонемент")

    def __str__(self):
        return self.user.username if self.user else f"Profile {self.id}"


    @receiver(post_save, sender=User)
    def on_user_create(sender, instance, created, *args, **kwargs):
        if created:
            Profile.objects.create(user=instance, role=Profile.Role.undefined) 

class Subscription(models.Model):
    name = models.TextField("Название")
    price = models.IntegerField("Цена")

    class Meta:
        verbose_name = "Подписка"
        verbose_name_plural = "Подписки"

    def __str__(self) -> str:
        return self.name
    
class Option(models.Model):
    name = models.TextField("Название")

    class Meta:
        verbose_name = "Опция"
        verbose_name_plural = "Опции"

    def __str__(self) -> str:
        return self.name

class OptionToSubscription(models.Model):
    subscription = models.ForeignKey(Subscription, on_delete=models.CASCADE)
    option = models.ForeignKey(Option, on_delete=models.CASCADE)

    class Meta:
        verbose_name = "Опция к подписке"
        verbose_name_plural = "Опции к подпискам"

    def __str__(self) -> str:
        return f"{self.subscription} - {self.option}"

class AppointmentCoach(models.Model):
    coach = models.ForeignKey(User, on_delete=models.CASCADE, related_name='coach_appointments', verbose_name="Тренер")
    user = models.ForeignKey(User, on_delete=models.CASCADE, related_name='user_appointments', verbose_name="Пользователь")
    data = models.DateTimeField("Дата и время")

    class Meta:
        verbose_name = "Запись к тренеру"
        verbose_name_plural = "Записи к тренеру"

    def __str__(self) -> str:
        return f"{self.user} - {self.coach}"

class AppointmentGroup(models.Model):
    name = models.TextField('Название')
    capacity = models.IntegerField('Вместимость')
    type = models.TextField('Тип')
    image = models.ImageField('Изображение', null=True )
    coach = models.ForeignKey(User, on_delete=models.CASCADE, null=True, blank=True, verbose_name="Тренер")
    data = models.DateTimeField("Дата и время", null=True)

    class Meta:
        verbose_name = "Запись на групповую тренировку"
        verbose_name_plural = "Записи на групповую тренеровку"

    def __str__(self) -> str:
        return self.name

class Additionally(models.Model):
    name = models.TextField('Название')

    class Meta:
        verbose_name = "Доп. услуга"
        verbose_name_plural = "Доп. услуги"

    def __str__(self) -> str:
        return self.name

class Picture(models.Model):
    image = models.ImageField("Картинка", upload_to="pictures/")
    
class Addres(models.Model):
    addres = models.TextField('Адрес')
    image = models.ImageField('Изображение', null=True )
    pictures = models.ManyToManyField(Picture, blank=True)
    
    class Meta:
        verbose_name = "Адрес"
        verbose_name_plural = "Адреса"
    
    def __str__(self) -> str:
        return self.addres

class AppointmentToGroup(models.Model):
    user = models.ForeignKey(User, on_delete=models.CASCADE, verbose_name="Пользователь")
    group = models.ForeignKey(AppointmentGroup, on_delete=models.CASCADE, verbose_name="Групповая тренировка")

    class Meta:
        verbose_name = "Запись клиента на групповую"
        verbose_name_plural = "Записи клиентов на групповые"

    def __str__(self) -> str:
        return f"Пользователь {self.user} -> {self.group}"