from datetime import datetime, timedelta

import pyotp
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

from gym.models import Addres, AppointmentToGroup, Picture, Profile, Subscription, Option, OptionToSubscription, AppointmentCoach, AppointmentGroup
from gym.serializers import AddresSerializer, AppointmentToGroupSerializer, PictureSerializer, SubscriptionSerializer, OptionSerializer, OptionToSubscriptionSerializer, AppointmentCoachSerializer, AppointmentGroupSerializer, UserSerializer
from gym.permissions import TotpRequired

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
    permission_classes = [TotpRequired]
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

    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get("name")
        min_price = self.request.query_params.get("min_price")
        max_price = self.request.query_params.get("max_price")

        if name:
            qs = qs.filter(name__icontains=name)
        if min_price:
            qs = qs.filter(price__gte=min_price)
        if max_price:
            qs = qs.filter(price__lte=max_price)
        return qs

class OptionViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    permission_classes = [TotpRequired]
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
    
    def get_queryset(self):
        qs = super().get_queryset()
        name = self.request.query_params.get("name")
        if name:
            qs = qs.filter(name__icontains=name)
        return qs

class OptionToSubscriptionViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    permission_classes = [TotpRequired]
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
    
    def get_queryset(self):
        qs = super().get_queryset()
        subscription = self.request.query_params.get("subscription")
        option = self.request.query_params.get("option")

        if subscription:
            qs = qs.filter(subscription_id=subscription)
        if option:
            qs = qs.filter(option_id=option)
        return qs

class AppointmentCoachViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    permission_classes = [TotpRequired]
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

        coach_id = self.request.query_params.get("coach")
        if coach_id:
            qs = qs.filter(coach_id=coach_id)

        data = self.request.query_params.get("data")
        if data:
            qs = qs.filter(data__date=data)

        return qs

class AppointmentGroupViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    permission_classes = [TotpRequired]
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

        name = self.request.query_params.get("name")
        group_type = self.request.query_params.get("type")
        coach_id = self.request.query_params.get("coach")
        capacity = self.request.query_params.get("capacity")
        data = self.request.query_params.get("data")

        if name:
            qs = qs.filter(name__icontains=name)
        if group_type:
            qs = qs.filter(type__icontains=group_type)
        if coach_id:
            qs = qs.filter(coach_id=coach_id)
        if capacity:
            qs = qs.filter(capacity__gte=capacity)
        if data:
            qs = qs.filter(data__date=data)

        return qs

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
    
    def get_queryset(self):
        qs = super().get_queryset()
        addres = self.request.query_params.get("addres")
        if addres:
            qs = qs.filter(addres__iregex=addres)
        return qs

class AppointmentToGroupViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    permission_classes = [TotpRequired]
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

        group_id = self.request.query_params.get("group")
        if group_id:
            qs = qs.filter(group_id=group_id)

        return qs
class PictureViewset(
    mixins.CreateModelMixin,
    mixins.UpdateModelMixin,
    mixins.RetrieveModelMixin,
    mixins.ListModelMixin,
    mixins.DestroyModelMixin,
    GenericViewSet
):
    permission_classes = [TotpRequired]
    queryset = Picture.objects.all()
    serializer_class = PictureSerializer


class UserViewset(mixins.ListModelMixin, GenericViewSet):
    queryset = User.objects.all()
    serializer_class = UserSerializer


class ProfileViewSet(GenericViewSet):
    queryset = User.objects.all()

    @action(detail=False, url_path="refresh-totp", methods=['POST'] )
    def refresh_totp(self, request, *args, **kwarg):
        random_str = pyotp.random_base32()
        self.request.user.profile.totp_key = random_str
        self.request.user.profile.save()

        k = pyotp.totp.TOTP( self.request.user.profile.totp_key)

        url = k.provisioning_uri(name=self.request.user.username, issuer_name="Качалка")

        return Response({
            "url": url
        })

    @action(detail=False, url_path="validate-totp", methods=["POST"])
    def validate_totp(self, request, *args, **kwarg):
        class InnerSerializer(serializers.Serializer):
                key = serializers.CharField()
                
        serializer = InnerSerializer(data = self.request.data)
        serializer.is_valid()

        k = pyotp.totp.TOTP( self.request.user.profile.totp_key)
        if k.verify(serializer.validated_data['key']):
            request.session["totp_activated"] = True
            request.session['totp_timeout'] = (datetime.now() + timedelta(seconds=30)).timestamp()
            return Response({'status' : 'ok'})

        request.session["totp_activated"] = False
        return Response({'status' : 'resticted'})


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
            self.request.session["totp_activated"] = False

        return Response({
            'success': success
        }, status=status_code)
