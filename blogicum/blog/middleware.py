from zoneinfo import ZoneInfo, ZoneInfoNotFoundError

from django.conf import settings
from django.utils import timezone


class TimezoneMiddleware:
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        tzname = request.COOKIES.get('django_timezone', settings.TIME_ZONE)

        try:
            user_timezone = ZoneInfo(tzname)
        except (ZoneInfoNotFoundError, ValueError):
            user_timezone = ZoneInfo(settings.TIME_ZONE)

        with timezone.override(user_timezone):
            return self.get_response(request)
