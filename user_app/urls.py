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
    # User urls
    path('list-profiles/', views.ListUsersProfileView.as_view(), name='profile_list'),
    path('list-all/', views.ListUsersAndProfileView.as_view(), name='user_and_profile_list'),
    path('auth/', include('dj_rest_auth.urls')),
    path('auth/registration/', include('dj_rest_auth.registration.urls')),
    path('update-profile-picture/', views.UpdateProfilePictureView.as_view(), name='update-profile_picture'),
    path('default-profile-images/', views.RetrieveDefaultProfilePicturesView.as_view(),
         name='default_profile_pictures'),
    # Tasks urls
    path('tasks/list-tasks/', views.ListTasksView.as_view(), name='task_list'),
    path('tasks/post-task/', views.CreateTaskView.as_view(), name='create_task'),
    path('tasks/<task_pk>/update-task/', views.UpdateTaskView.as_view(), name='update_task'),
    path('tasks/<task_pk>/delete-task/', views.DeleteTaskView.as_view(), name='delete_task'),
    # Events urls
    path('events/list-events/', views.ListEventsView.as_view(), name='event_list'),
    path('events/post-event/', views.CreateEventView.as_view(), name='create_event'),
    path('events/<event_pk>/assign-user/', views.AssignUserToEventView.as_view(), name='assign_to_user'),
    path('events/<event_pk>/unassign-user/', views.UnAssignUserFromEventView.as_view(), name='assign_to_user'),
    path('events/<event_pk>/update-event/', views.UpdateEventView.as_view(), name='update_event'),
    path('events/<event_pk>/delete-event/', views.DeleteEventView.as_view(), name='delete_event')
]
