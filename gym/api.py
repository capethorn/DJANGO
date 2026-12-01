from rest_framework.viewsets import GenericViewSet
from rest_framework import mixins
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework import serializers
from django.db.models import Avg, Count, Max, Min, Q, Sum
from django.contrib.auth.models import User
from django.contrib.auth import logout as django_logout
from django.contrib.auth import login as django_login
from django.contrib.auth import authenticate

from gym.models import Addres, AppointmentToGroup, Picture, Profile, Subscription, Option, OptionToSubscription, AppointmentCoach, AppointmentGroup, Additionally
from gym.serializers import AddresSerializer, AppointmentToGroupSerializer, PictureSerializer, SubscriptionSerializer, OptionSerializer, OptionToSubscriptionSerializer, AppointmentCoachSerializer, AppointmentGroupSerializer, AdditionallySerializer, UserSerializer


def is_coach(user):
    return user.profile.role == Profile.Role.coach

class SubscriptionViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Subscription.objects.all()
    serializer_class = SubscriptionSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        avg = serializers.FloatField()
        max = serializers.IntegerField()
        min = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Subscription.objects.aggregate(
            count=Count("*"),
            avg=Avg("price"),
            max=Max("price"),
            min=Min("price"),
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

    @action(detail=True, methods=["post"])
    def choose(self, request, pk=None):
        profile, created = Profile.objects.get_or_create(user=request.user)
        profile.subscription = self.get_object()
        profile.save()
        return Response()

class OptionViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Option.objects.all()
    serializer_class = OptionSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        used_options = serializers.IntegerField()
        unused_options = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Option.objects.aggregate(
            count=Count("id", distinct=True),
            used_options=Count("id", filter=Q(optiontosubscription__isnull=False), distinct=True),
            unused_options=Count("id", filter=Q(optiontosubscription__isnull=True), distinct=True),
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

class OptionToSubscriptionViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = OptionToSubscription.objects.all()
    serializer_class = OptionToSubscriptionSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        subs_count = serializers.IntegerField()
        options_count = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = OptionToSubscription.objects.aggregate(
            count=Count("*"),
            subs_count=Count("subscription", distinct=True),
            options_count=Count("option", distinct=True),
        )

        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

class AppointmentCoachViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = AppointmentCoach.objects.all()
    serializer_class = AppointmentCoachSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        count_coach = serializers.IntegerField()
        count_client = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        app_stats = AppointmentCoach.objects.aggregate(
            count=Count("id")
        )
        profile_stats = Profile.objects.aggregate(
            count_coach=Count("user", filter=Q(role=2)),
            count_client=Count("user", filter=Q(role=1)),
        )
        stats = {**app_stats, **profile_stats}
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    def get_queryset(self):
        qs = super().get_queryset()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        elif is_coach(self.request.user):
            qs = qs.filter(coach=self.request.user)
        else:
            qs = qs.filter(user=self.request.user)

        return qs

class AppointmentGroupViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = AppointmentGroup.objects.all()
    serializer_class = AppointmentGroupSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        total_capacity = serializers.IntegerField()
        avg_capacity = serializers.FloatField()
        max_capacity = serializers.IntegerField()  

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = AppointmentGroup.objects.aggregate(
            count=Count("id"),
            total_capacity=Sum("capacity"),
            avg_capacity=Avg("capacity"),
            max_capacity=Max("capacity"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

    def get_queryset(self):
        qs = super().get_queryset()
        if is_coach(self.request.user):
            qs = qs.filter(coach=self.request.user)

        return qs

class AdditionallyViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Additionally.objects.all()
    serializer_class = AdditionallySerializer

class AddresViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Addres.objects.all()
    serializer_class = AddresSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        with_image = serializers.IntegerField()
        album_photos = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = Addres.objects.aggregate(
            count=Count("id", distinct=True),
            with_image=Count("id", filter=~Q(image=""), distinct=True),
            album_photos=Count("pictures"),
        )
        serializer = self.StatsSerializer(instance=stats)
        return Response(serializer.data)

class AppointmentToGroupViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = AppointmentToGroup.objects.all()
    serializer_class = AppointmentToGroupSerializer

    class StatsSerializer(serializers.Serializer):
        count = serializers.IntegerField()
        unique_users = serializers.IntegerField()
        unique_groups = serializers.IntegerField()

    @action(detail=False, methods=["GET"], url_path="stats")
    def get_stats(self, request, *args, **kwargs):
        stats = AppointmentToGroup.objects.aggregate(
            count=Count("id"),
            unique_users=Count("user", distinct=True),
            unique_groups=Count("group", distinct=True),
        )
        serializer = self.StatsSerializer(instance=stats)

        return Response(serializer.data)

    def get_queryset(self):
        qs = super().get_queryset()

        if self.request.user.is_superuser:
            user_id = self.request.query_params.get("user")
            if user_id:
                qs = qs.filter(user_id=user_id)
        elif is_coach(self.request.user):
            qs = qs.filter(group__coach=self.request.user)
        else:
            qs = qs.filter(user=self.request.user)

        return qs

class PictureViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    queryset = Picture.objects.all()
    serializer_class = PictureSerializer


class UserViewset(mixins.ListModelMixin, GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="me", methods=['GET'])
    def get_me(self, request, *args, **kwargs):
        data = {
            'is_authenticated': self.request.user.is_authenticated
        }
        if self.request.user.is_authenticated:
            profile, created = Profile.objects.get_or_create(user=self.request.user)
            data.update({
                "username": self.request.user.username,
                "id": self.request.user.id,
                "is_superuser": self.request.user.is_superuser,
                "role": profile.role,
                "subscription": profile.subscription_id,
            })

        return Response(data=data)

    @action(detail=False, url_path="logout", methods=['POST'])
    def logout(self, *args, **kwargs):
        django_logout(self.request)

        return Response()

    @action(detail=False, url_path="login", methods=['POST'])
    def login(self, *args, **kwargs):
        username = self.request.data['username']
        password = self.request.data['password']

        success = False
        status_code = 403

        user = authenticate(username=username, password=password)
        if user:
            success = True
            status_code = 200
            django_login(self.request, user)

        return Response({
            'success': success
        }, status=status_code)
