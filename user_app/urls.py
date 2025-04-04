from django.urls import path, include

from user_app.views.user_management_views import *
from user_app.views.task_management_views import *
from user_app.views.objective_management_views import *
from user_app.views.proposal_management_views import *
from user_app.views.media_management_views import *
from user_app.views.full_management_views import *

# from dj_rest_auth.registration.urls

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
    path('list-profiles/', ListUsersProfileView.as_view(), name='profile_list'),
    path('list-all/', ListUsersAndProfileView.as_view(), name='user_and_profile_list'),
    path('list-all/<tipo>/', FilterUsersAndProfileView.as_view(), name='filter_user_and_profile_list'),
    path('auth/', include('dj_rest_auth.urls')),
    path('auth/registration/', include('dj_rest_auth.registration.urls')),
    path('update-profile/<user_id>/', UpdateUserProfileView.as_view(), name='update_profile'),
    path('update-profile-picture/', UpdateProfilePictureView.as_view(), name='update-profile_picture'),
    path('default-profile-images/', RetrieveDefaultProfilePicturesView.as_view(),
         name='default_profile_pictures'),
    path('assign-overseer/', AssignOverseerView.as_view(), name='assign_overseer'),
    path('unassign-overseer/', UnassignOverseerView.as_view(), name='unassign_overseer'),
    # Tasks urls
    path('tasks/list-tasks-events/', ListTasksView.as_view(), name='task-event-list'),
    path('tasks/list-tasks-events/<user>/', FilterListTasksView.as_view(), name='filter-task-event-list'),
    path('tasks/normal/create/', CreateNormalTaskView.as_view(), name='create-normal-task'),
    path('tasks/punctual/create/', CreatePunctualTaskView.as_view(), name='create-punctual-task'),
    path('tasks/event/create/', CreateEventView.as_view(), name='create-event'),
    path('tasks/normal/update/<int:pk>/', UpdateNormalTaskView.as_view(), name='update-normal-task'),
    path('tasks/punctual/update/<int:pk>/', UpdatePunctualTaskView.as_view(), name='update-punctual-task'),
    path('tasks/event/update/<int:pk>/', UpdateEventView.as_view(), name='update-event'),
    path('tasks/normal/delete/<int:pk>/', DeleteNormalTaskView.as_view(), name='delete-normal-task'),
    path('tasks/punctual/delete/<int:pk>/', DeletePunctualTaskView.as_view(), name='delete-punctual-task'),
    path('tasks/event/delete/<int:pk>/', DeleteEventView.as_view(), name='delete-event'),
    path('tasks/assign-user/', AssignTaskView.as_view(), name='assign_task_to_user'),
    path('tasks/unassign-user/', UnassignTaskView.as_view(), name='unassign_task_from_user'),
    path('tasks/deliver-task/', DeliverTaskView.as_view(), name='deliver_task'),
    path('tasks/complete-user-task/', CompleteTaskView.as_view(), name='complete-user-task'),
    # Objectives urls
    path('objectives/', ListObjectiveView.as_view(), name='objectives'),
    path('objectives-tasks/', ListObjectiveAndTaskView.as_view(), name='objectives-tasks'),
    path('objectives/create/', CreateObjectiveView.as_view(), name='create-objective'),
    path('objectives/update/<int:pk>/', UpdateObjectiveView.as_view(), name='update-objective'),
    path('objectives/delete/<int:pk>/', DeleteObjectiveView.as_view(), name='delete-objective'),
    path('objectives/add-task-to-objective/', AddTaskToObjectiveView.as_view(), name='add-task-to-objective'),
    path('objectives/remove-task-from-objective/', RemoveTaskFromObjectiveView.as_view(),
         name='remove-task-from-objective'),
    path('objectives/assign-objective-to-user/', AssignObjectiveCView.as_view(), name='assign-objective-to-user'),
    path('objectives/unassign-objective-to-user/', UnassignObjectiveCView.as_view(),
         name='unassign-objective-to-user'),
    # Proposals
    path('proposals/', ListProposalView.as_view(), name='proposals'),
    path('proposals/create/', CreateProposalView.as_view(), name='create-proposal'),
    path('proposals/<int:pk>/update/', UpdateProposalView.as_view(), name='update-proposal'),
    path('proposals/<int:pk>/delete/', DeleteProposalView.as_view(), name='delete-proposal'),
    path('proposals/UserProfile/', ListUserProfileProposalsView.as_view(), name='user-profile-proposal'),
    path('proposals/<int:pk>/UserProfile/create/', CreateUserProfileProposalView.as_view(),
         name='user-profile-proposal-create'),
    path('proposals/<int:pk1>/UserProfile/<int:pk2>/update/', UpdateUserProfileProposalView.as_view(),
         name='user-profile-proposal-update'),
    path('proposals/<int:pk1>/UserProfile/<int:pk2>/delete/', DeleteUserProfileProposalView.as_view(),
         name='user-profile-proposal-delete'),
    # FullUser, FullObjTsk, FullProcess
    path('full/full-user/', FullUserCView.as_view(), name='full-user'),
    path('full/full-obj-tsk/', FullObjectiveAndTaskCView.as_view(), name='full-obj-tsk'),
]
