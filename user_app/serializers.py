from dj_rest_auth.serializers import UserDetailsSerializer
from user_app.models import Profile


class UserProfileDetailsSerializer(UserDetailsSerializer):
    profile = Profile(many=False, read_only=True)

    class Meta(UserDetailsSerializer.Meta):
        fields = UserDetailsSerializer.Meta.fields + ('profile',)
        read_only_fields = ('',)
