from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.exceptions import ValidationError
from django.db import IntegrityError, transaction
from rest_framework import permissions, serializers, status
from rest_framework.response import Response
from rest_framework.throttling import ScopedRateThrottle
from rest_framework.views import APIView
from rest_framework_simplejwt.views import TokenObtainPairView

from impact_tracker.models import EntrySubmission, SDG
from services.classifier import classifier


class RegistrationSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, trim_whitespace=False, max_length=128)

    class Meta:
        model = get_user_model()
        fields = ("username", "password")

    def validate(self, attrs):
        try:
            validate_password(attrs["password"], get_user_model()(username=attrs["username"]))
        except ValidationError as error:
            raise serializers.ValidationError({"password": error.messages}) from error
        return attrs

    def create(self, validated_data):
        try:
            with transaction.atomic():
                return get_user_model().objects.create_user(**validated_data)
        except IntegrityError as error:
            raise serializers.ValidationError({"username": "This username is already taken."}) from error


class RegistrationView(APIView):
    permission_classes = [permissions.AllowAny]
    authentication_classes = []
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"

    def post(self, request):
        registration = RegistrationSerializer(data=request.data)
        registration.is_valid(raise_exception=True)
        registration.save()
        return Response(registration.data, status=status.HTTP_201_CREATED)


class LoginView(TokenObtainPairView):
    throttle_classes = [ScopedRateThrottle]
    throttle_scope = "auth"


class AccountView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def get(self, request):
        return Response({"username": request.user.get_username()})


class EntryPreviewSerializer(serializers.Serializer):
    title = serializers.CharField(max_length=500)
    description = serializers.CharField(max_length=10000)


class EntryPreviewView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        preview = EntryPreviewSerializer(data=request.data)
        preview.is_valid(raise_exception=True)
        title = preview.validated_data["title"]
        description = preview.validated_data["description"]
        matches = classifier.classify(f"{title} {description}")
        goals = SDG.objects.in_bulk(match["sdg"] for match in matches)
        return Response({"sdg_impacts": [
            {
                "sdg_goal": match["sdg"],
                "score": round(match["score"] * 100),
                "justification": match["justification"],
                "sdg_goal_detail": {
                    "number": match["sdg"],
                    "name": goals[match["sdg"]].name,
                    "description": goals[match["sdg"]].description,
                } if match["sdg"] in goals else None,
            }
            for match in matches
        ]})


class EntrySubmissionSerializer(serializers.ModelSerializer):
    description = serializers.CharField(max_length=10000)

    class Meta:
        model = EntrySubmission
        fields = (
            "id", "activity_type", "title", "description",
            "lead_author_username", "lead_author_email", "user_agreed", "status",
        )
        read_only_fields = ("status",)


class EntrySubmissionView(APIView):
    permission_classes = [permissions.IsAuthenticated]

    def post(self, request):
        submission = EntrySubmissionSerializer(data=request.data)
        submission.is_valid(raise_exception=True)
        submission.save(submitted_by=request.user)
        return Response(submission.data, status=status.HTTP_201_CREATED)
