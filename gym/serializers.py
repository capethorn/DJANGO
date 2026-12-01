from rest_framework import serializers
from django.contrib.auth.models import User

from gym.models import (
    Additionally, Addres, AppointmentCoach, AppointmentGroup, AppointmentToGroup, Picture, 
    Subscription, Option, OptionToSubscription
)

class SubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Subscription
        fields = ['id', 'name', 'price']

class OptionToSubscriptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = OptionToSubscription
        fields = ['id', 'subscription', 'option']

class OptionSerializer(serializers.ModelSerializer):
    class Meta:
        model = Option
        fields = ['id', 'name']

class AppointmentCoachSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = AppointmentCoach
        fields = ['id', 'coach', 'user', 'data']
        read_only_fields = ['user']

class AppointmentGroupSerializer(serializers.ModelSerializer):
    count = serializers.IntegerField(source='appointmenttogroup_set.count', read_only=True)

    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['coach'] = self.context['request'].user
        return super().create(validated_data)

    class Meta:
        model = AppointmentGroup
        fields = ['id', 'name', 'capacity', 'type', 'image', 'coach', 'data', 'count']
        read_only_fields = ['coach']

class AdditionallySerializer(serializers.ModelSerializer):
    class Meta:
        model = Additionally
        fields = ['id', 'name']

class PictureSerializer(serializers.ModelSerializer):
    class Meta:
        model = Picture
        fields = ['id', 'image']

class AddresSerializer(serializers.ModelSerializer):
    album = PictureSerializer(source='pictures', many=True, read_only=True)

    class Meta:
        model = Addres
        fields = ['id', 'addres', 'image', 'pictures', 'album']

class AppointmentToGroupSerializer(serializers.ModelSerializer):
    def create(self, validated_data):
        if 'request' in self.context:
            validated_data['user'] = self.context['request'].user

        group = validated_data['group']
        if group.appointmenttogroup_set.count() >= group.capacity:
            raise serializers.ValidationError("Мест нет")

        return super().create(validated_data)

    class Meta:
        model = AppointmentToGroup
        fields = ['id', 'user', 'group']
        read_only_fields = ['user']


class UserSerializer(serializers.ModelSerializer):
    role = serializers.IntegerField(source='profile.role', read_only=True)

    class Meta:
        model = User
        fields = ['id', 'username', 'role']
