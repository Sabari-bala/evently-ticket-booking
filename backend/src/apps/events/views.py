from django.core.exceptions import ValidationError
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView

from apps.events.permissions import IsAdminRole
from apps.events.serializers import EventSerializer
from apps.events.services import EventCodeConflict, create_event


class EventCollectionView(APIView):
    permission_classes = [IsAdminRole]

    def post(self, request):
        serializer = EventSerializer(data=request.data)
        serializer.is_valid(raise_exception=True)

        try:
            event = create_event(
                data=serializer.validated_data,
                created_by=request.user,
            )
        except EventCodeConflict:
            return Response(
                {"event_code": ["This event code is already in use."]},
                status=status.HTTP_409_CONFLICT,
            )
        except ValidationError as exc:
            return Response(
                {"detail": exc.message_dict if hasattr(exc, "message_dict") else exc.messages},
                status=status.HTTP_400_BAD_REQUEST,
            )

        response_serializer = EventSerializer(event)

        return Response(
            response_serializer.data,
            status=status.HTTP_201_CREATED,
        )