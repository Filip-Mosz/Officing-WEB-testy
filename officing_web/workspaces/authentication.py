from rest_framework.authentication import SessionAuthentication


class CustomSessionAuthentication(SessionAuthentication):

    def authenticate_header(self, request):
        return "Session"