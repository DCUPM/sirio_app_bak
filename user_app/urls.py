from django.urls import path, include
from user_app import views

# from dj_rest_auth.jwt_auth import get_refresh_view
# from dj_rest_auth.serializers import UserDetailsSerializer
# from dj_rest_auth.registration.views import RegisterView
# from dj_rest_auth.views import LoginView, LogoutView, UserDetailsView
# from rest_framework_simplejwt.views import TokenVerifyView
# from .views import ProfileViewset

urlpatterns = [
    # path("register/", RegisterView.as_view(), name="rest_register"),
    # path("login/", LoginView.as_view(), name="rest_login"),
    # path("logout/", LogoutView.as_view(), name="rest_logout"),
    # path("user/", UserDetailsView.as_view(), name="rest_user_details"),
    # path("token/verify/", TokenVerifyView.as_view(), name="token_verify"),
    # path("token/refresh/", get_refresh_view().as_view(), name="token_refresh"),
    path('list-profiles/', views.ListUsersProfile.as_view(), name='profile_list'),
    path('list-user-profile/', views.ListUsersAndProfile.as_view(), name='user_and_profile_list'),
    path('auth/', include('dj_rest_auth.urls')),
    path('auth/registration/', include('dj_rest_auth.registration.urls')),
    path('tasks/list-tasks/', views.ListTasks.as_view(), name='task_list'),
    path('update-profile-picture/', views.UpdateProfilePictureView.as_view(), name='update-profile_picture'),
    path('default-profile-images/', views.RetrieveDefaultProfilePicturesView.as_view(),
         name='default_profile_pictures')
]
