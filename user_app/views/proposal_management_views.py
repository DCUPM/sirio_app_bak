import traceback

from rest_framework import generics
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from drf_spectacular.types import OpenApiTypes
from drf_spectacular.utils import OpenApiExample, OpenApiResponse, OpenApiParameter, extend_schema

from user_app.serializers import *
from user_app.utils import *

class ListProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="List proposals",
        description=(
                "Retrieves proposals depending on the user type:\n\n"
                "- **Staff users**: Retrieve all proposals in the system.\n"
                "- **Normal users**: Retrieve only proposals created by themselves.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- All authenticated users can access this endpoint.\n\n"
                "**Behavior:**\n"
                "- Returns a list of proposals serialized with `ProposalSerializer`.\n"
                "- Response includes `creation_date` and `modification_date`.\n"
                "- Logs actions for both staff and non-staff users.\n"
                "- Catches unexpected errors and logs them."
        ),
        responses={
            200: OpenApiResponse(
                description="List of proposals successfully retrieved.",
                examples=[
                    OpenApiExample(
                        name="Staff user - All proposals",
                        summary="Example response for staff user (simplified, no audit fields)",
                        value=[
                            {
                                "id": 1,
                                "status": 0,  # Pending
                                "reason": None,
                                "description": "Proposal for Project X implementation"
                            },
                            {
                                "id": 2,
                                "status": 1,  # Accepted
                                "reason": "Approved by manager",
                                "description": "Proposal for AI research"
                            }
                        ],
                        response_only=True,
                        status_codes=["200"]
                    ),
                    OpenApiExample(
                        name="Normal user - Own proposals only",
                        summary="Example response for non-staff user (simplified, no audit fields)",
                        value=[
                            {
                                "id": 5,
                                "status": 2,  # Rejected
                                "reason": "Insufficient details provided",
                                "description": "My personal proposal for budget increase"
                            }
                        ],
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Unexpected error while retrieving proposals.",
                examples=[
                    OpenApiExample(
                        name="Unexpected error",
                        summary="Internal processing error",
                        value={"error": "Failed to retrieve proposals"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="listProposals"
    )
    def get(self, request):
        try:
            user = request.user

            # Determine proposals based on user type
            if user.is_staff:
                proposals = Proposal.objects.all()
                info_logger.info(
                    f"Staff user {user.id} requested all proposals",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Proposal',
                        'view_name': self.__class__.__name__,
                    }
                )
            else:
                proposals = Proposal.objects.filter(creation_user=user)
                info_logger.info(
                    f"User {user.id} requested their own proposals",
                    extra={
                        'user': request.user,
                        'action': 'list',
                        'object_type': 'Proposal',
                        'view_name': self.__class__.__name__,
                    }
                )

            # Serialize the proposals
            serializer = ProposalSerializer(proposals, many=True)
            info_logger.info(
                f"Proposals listed successfully for user {user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error retrieving proposals for user \
                {request.user.id if request.user.is_authenticated else 'Unknown'}: {str(e)}",
                extra={
                    'user': request.user if request.user.is_authenticated else None,
                    'action': 'list',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response(
                {'error': 'Failed to retrieve proposals'}, status=status.HTTP_400_BAD_REQUEST
            )


class CreateProposalView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    queryset = Proposal.objects.all()
    serializer_class = ProposalSerializer

    @extend_schema(
        summary="Create a new proposal",
        description=(
                "Allows authenticated users to create a new proposal.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- All authenticated users can create proposals.\n\n"
                "**Behavior:**\n"
                "- On success, returns the created proposal.\n"
                "- Logs creation success or failure.\n"
                "- Handles unexpected errors with a 400 response."
        ),
        request=ProposalSerializer,
        responses={
            201: OpenApiResponse(
                description="Proposal successfully created.",
                examples=[
                    OpenApiExample(
                        name="Successful creation",
                        summary="Proposal created successfully",
                        value={
                            "id": 10,
                            "status": 0,  # Pending
                            "reason": "Proposal for a new system improvement",
                            "description": "This proposal suggests enhancing system performance."
                        },
                        response_only=True,
                        status_codes=["201"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Failed to create proposal due to validation or unexpected error.",
                examples=[
                    OpenApiExample(
                        name="Validation error",
                        summary="Missing description",
                        value={"error": "Failed to create proposal"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="createProposal"
    )
    def create(self, request, *args, **kwargs):
        try:
            response = super().create(request, *args, **kwargs)
            created_proposal_id = response.data.get('id')
            info_logger.info(
                f"Proposal with id {created_proposal_id} created successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_id': created_proposal_id,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return response

        except Exception as e:
            error_logger.error(
                f"Error creating proposal by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to create proposal'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateProposalView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    queryset = Proposal.objects.all()
    serializer_class = ProposalSerializer

    @extend_schema(
        summary="Update a proposal",
        description=(
                "Allows **staff users** to update an existing proposal.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- Only staff users can update proposals.\n\n"
                "**Behavior:**\n"
                "- Updates the provided fields (`status`, `reason`, `description`).\n"
                "- Returns the updated proposal on success.\n"
                "- Returns appropriate error messages if validation fails, "
                "the proposal does not exist, or the user lacks permission."
        ),
        request=ProposalSerializer,
        responses={
            200: OpenApiResponse(
                description="Proposal successfully updated.",
                examples=[
                    OpenApiExample(
                        name="Successful update",
                        summary="Proposal updated",
                        value={
                            "id": 5,
                            "status": 1,  # Accepted
                            "reason": "Proposal accepted after review",
                            "description": "This proposal suggests enhancing the reporting system."
                        },
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Failed to update proposal due to validation or unexpected error.",
                examples=[
                    OpenApiExample(
                        name="Validation error",
                        summary="Invalid field value",
                        value={"error": "Failed to update proposal"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="User not authorized to update proposals.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-staff user attempting update",
                        value={"error": "Only staff users can update proposals"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            )
        },
        operation_id="updateProposal"
    )
    def update(self, request, *args, **kwargs):
        if not request.user.is_staff:
            return Response(
                {'error': 'Only staff users can update proposals'},
                status=status.HTTP_403_FORBIDDEN
            )

        try:
            proposal = self.get_object()
            serializer = self.get_serializer(proposal, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            info_logger.info(
                f"Proposal with id {proposal.id} updated successfully by staff user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': proposal.id,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )

            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            error_logger.error(
                f"Error updating proposal by staff user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to update proposal'}, status=status.HTTP_400_BAD_REQUEST)


class DeleteProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="Delete a proposal",
        description=(
                "Allows **staff users** to delete an existing proposal by ID.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- Only staff users can delete proposals.\n\n"
                "**Behavior:**\n"
                "- Returns confirmation message if deletion is successful.\n"
                "- Returns error if the proposal does not exist, "
                "the user is not staff, or an unexpected error occurs."
        ),
        responses={
            200: OpenApiResponse(
                description="Proposal successfully deleted.",
                examples=[
                    OpenApiExample(
                        name="Successful deletion",
                        summary="Proposal deleted",
                        value={"message": "Proposal 5 deleted successfully"},
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Non-staff user attempted to delete a proposal.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="User without staff role",
                        value={"error": "Only staff users can delete proposals"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            ),
            404: OpenApiResponse(
                description="The specified proposal was not found.",
                examples=[
                    OpenApiExample(
                        name="Proposal not found",
                        summary="Deletion attempted for non-existent proposal",
                        value={"error": "Proposal 99 not found"},
                        response_only=True,
                        status_codes=["404"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Generic error occurred during deletion.",
                examples=[
                    OpenApiExample(
                        name="Deletion error",
                        summary="Unexpected exception during deletion",
                        value={"error": "Failed to delete proposal"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="deleteProposal"
    )
    def delete(self, request, pk):
        # Check if the user is staff
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: Non-staff user {request.user.id} attempted to delete proposal {pk}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can delete proposals'}, status=status.HTTP_403_FORBIDDEN)

        try:
            # Fetch the proposal to delete
            proposal = Proposal.objects.get(id=pk)
            proposal.delete()

            info_logger.info(
                f"Proposal {pk} deleted successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': f'Proposal {pk} deleted successfully'}, status=status.HTTP_200_OK)

        except Proposal.DoesNotExist:
            error_logger.error(
                f"Proposal {pk} not found. Deletion attempted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'Proposal {pk} not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_logger.error(
                f"Error deleting proposal {pk} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk,
                    'object_type': 'Proposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to delete proposal'}, status=status.HTTP_400_BAD_REQUEST)


class ListUserProfileProposalsView(ListAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = UserProfileProposalSerializer

    @extend_schema(
        summary="List UserProfileProposals",
        description=(
                "Retrieve a list of **UserProfileProposals**.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- Non-staff users only see their own proposals.\n"
                "- Staff users can filter results using query parameters.\n\n"
                "**Available filters (staff only):**\n"
                "- `user_id`: Filter by user ID.\n"
                "- `proposal_id`: Filter by proposal ID."
        ),
        parameters=[
            OpenApiParameter(
                name="user_id",
                type=int,
                required=False,
                description="Filter by user ID (staff only)."
            ),
            OpenApiParameter(
                name="proposal_id",
                type=int,
                required=False,
                description="Filter by proposal ID (staff only)."
            ),
        ],
        responses={
            200: OpenApiResponse(
                description="List of UserProfileProposals retrieved successfully.",
                examples=[
                    OpenApiExample(
                        name="Successful listing",
                        summary="Single result example",
                        value=[
                            {
                                "id": 1,
                                "nombre": "John",
                                "apellidos": "Doe",
                                "dni_nie_pasaporte": "12345678A",
                                "fecha_nacimiento": "1990-01-01",
                                "profile_picture": None,
                                "hogar": 1,
                                "tipo": 0,
                                "proposal": 1,
                                "user_profile": 1,
                                "user": 13
                            }
                        ],
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Error occurred while retrieving UserProfileProposals.",
                examples=[
                    OpenApiExample(
                        name="Listing error",
                        summary="Unexpected exception during listing",
                        value={"error": "Failed to retrieve UserProfileProposals"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="listUserProfileProposals"
    )
    def get_queryset(self):
        user = self.request.user
        queryset = UserProfileProposal.objects.all()

        if not user.is_staff:
            # Restrict to the user's own UserProfileProposals if not staff
            queryset = queryset.filter(user=user)
        else:
            # Apply filters for staff users
            user_id = self.request.GET.get('user_id')
            proposal_id = self.request.GET.get('proposal_id')

            if user_id:
                queryset = queryset.filter(user__id=user_id)
            if proposal_id:
                queryset = queryset.filter(proposal__id=proposal_id)

        return queryset

    def list(self, request, *args, **kwargs):
        try:
            queryset = self.get_queryset()
            serializer = self.get_serializer(queryset, many=True)

            # Log successful listing
            info_logger.info(
                f"UserProfileProposals listed successfully for user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data, status=status.HTTP_200_OK)

        except Exception as e:
            # Log error on listing failure
            error_logger.error(
                f"Error listing UserProfileProposals for user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'list',
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),  # Include stack trace for debugging
                }
            )
            return Response({'error': 'Failed to retrieve UserProfileProposals'}, status=status.HTTP_400_BAD_REQUEST)


class CreateUserProfileProposalView(generics.CreateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = UserProfileProposalSerializer

    @extend_schema(
        summary="Create a UserProfileProposal",
        description=(
                "Create a new **UserProfileProposal** linked to a specific Proposal.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- The `proposal_id` must be provided in the URL.\n"
                "- The `user` field is automatically set to the authenticated user.\n"
                "- The `proposal` field is automatically set to the Proposal in the URL."
        ),
        request=UserProfileProposalSerializer,
        responses={
            201: OpenApiResponse(
                description="UserProfileProposal created successfully.",
                examples=[
                    OpenApiExample(
                        name="Successful creation",
                        summary="Example of created UserProfileProposal",
                        value={
                            "id": 1,
                            "nombre": "John",
                            "apellidos": "Doe",
                            "dni_nie_pasaporte": "12345678A",
                            "fecha_nacimiento": "1990-01-01",
                            "profile_picture": None,
                            "hogar": 1,
                            "tipo": 0,
                            "proposal": 5,
                            "user_profile": None,
                            "user": 13
                        },
                        response_only=True,
                        status_codes=["201"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Invalid request or missing required data.",
                examples=[
                    OpenApiExample(
                        name="Missing proposal_id",
                        summary="When proposal_id is not provided in URL",
                        value={"error": "proposal_id is required in the URL"},
                        response_only=True,
                        status_codes=["400"]
                    ),
                    OpenApiExample(
                        name="General creation error",
                        summary="Unexpected error when creating",
                        value={"error": "Failed to create UserProfileProposal"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            ),
            404: OpenApiResponse(
                description="Proposal not found.",
                examples=[
                    OpenApiExample(
                        name="Proposal does not exist",
                        summary="When the proposal with given id is not found",
                        value={"error": "Proposal with id 99 does not exist"},
                        response_only=True,
                        status_codes=["404"]
                    )
                ]
            )
        },
        operation_id="createUserProfileProposal"
    )
    def create(self, request, *args, **kwargs):
        proposal_id = None
        try:
            proposal_id = self.kwargs.get('pk')

            if not proposal_id:
                error_logger.error(
                    "Missing proposal_id in the URL",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': 'proposal_id is required in the URL'},
                    status=status.HTTP_400_BAD_REQUEST
                )

            try:
                proposal = Proposal.objects.get(id=proposal_id)
            except Proposal.DoesNotExist:
                error_logger.error(
                    f"Proposal with id {proposal_id} does not exist",
                    extra={
                        'user': request.user,
                        'action': 'create',
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': f'Proposal with id {proposal_id} does not exist'},
                    status=status.HTTP_404_NOT_FOUND
                )

            # Add the proposal ID to the request data
            data = request.data.copy()
            data['proposal'] = proposal_id
            data['user'] = request.user.id  # Ensure the user is added to the proposal

            serializer = self.get_serializer(data=data)
            serializer.is_valid(raise_exception=True)
            self.perform_create(serializer)

            created_proposal_id = serializer.data.get('id')
            info_logger.info(
                f"UserProfileProposal with id {created_proposal_id} created successfully for \
                Proposal {proposal_id} by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_id': created_proposal_id,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            headers = self.get_success_headers(serializer.data)
            return Response(serializer.data, status=status.HTTP_201_CREATED, headers=headers)

        except Exception as e:
            error_logger.error(
                f"Error creating UserProfileProposal for Proposal {proposal_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'create',
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to create UserProfileProposal'}, status=status.HTTP_400_BAD_REQUEST)


class UpdateUserProfileProposalView(generics.UpdateAPIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]
    serializer_class = UserProfileProposalSerializer
    queryset = UserProfileProposal.objects.all()

    @extend_schema(
        summary="Update a UserProfileProposal",
        description=(
                "Update a **UserProfileProposal** linked to a specific Proposal.\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- Only staff users or the owner of the UserProfileProposal can update it.\n"
                "- Cannot update a validated Proposal (`status != 0`).\n"
                "- `proposal_id` (`pk1`) and `user_profile_proposal_id` (`pk2`) must be provided in the URL."
        ),
        request=UserProfileProposalSerializer,
        responses={
            200: OpenApiResponse(
                description="UserProfileProposal updated successfully.",
                examples=[
                    OpenApiExample(
                        name="Successful update",
                        summary="Example of updated UserProfileProposal",
                        value={
                            "id": 1,
                            "nombre": "Jane",
                            "apellidos": "Doe",
                            "dni_nie_pasaporte": "12345678A",
                            "fecha_nacimiento": "1990-01-01",
                            "profile_picture": None,
                            "hogar": 1,
                            "tipo": 0,
                            "proposal": 5,
                            "user_profile": None,
                            "user": 13
                        },
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Forbidden action.",
                examples=[
                    OpenApiExample(
                        name="Validated proposal",
                        summary="Cannot update validated proposal",
                        value={"error": "Cannot update a validated proposal."},
                        response_only=True,
                        status_codes=["403"]
                    ),
                    OpenApiExample(
                        name="Permission denied",
                        summary="User not allowed to update this UserProfileProposal",
                        value={"error": "You do not have permission to update this proposal."},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            ),
            404: OpenApiResponse(
                description="Not found.",
                examples=[
                    OpenApiExample(
                        name="Proposal not found",
                        summary="Proposal does not exist",
                        value={"error": "Proposal with id 99 does not exist."},
                        response_only=True,
                        status_codes=["404"]
                    ),
                    OpenApiExample(
                        name="UserProfileProposal not found",
                        summary="UserProfileProposal does not exist under given proposal",
                        value={"error": "UserProfileProposal with id 55 for Proposal 99 does not exist."},
                        response_only=True,
                        status_codes=["404"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Unexpected error while updating.",
                examples=[
                    OpenApiExample(
                        name="General update error",
                        summary="Error during update process",
                        value={"error": "Failed to update UserProfileProposal"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="updateUserProfileProposal"
    )
    def update(self, request, *args, **kwargs):
        proposal_id = self.kwargs.get('pk1')
        user_profile_proposal_id = self.kwargs.get('pk2')

        try:
            try:
                proposal = Proposal.objects.get(id=proposal_id)
            except Proposal.DoesNotExist:
                error_logger.error(
                    f"Proposal {proposal_id} not found. Update attempted for UserProfileProposal {user_profile_proposal_id} by user {request.user.id}.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': proposal_id,
                        'object_type': 'Proposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': f"Proposal with id {proposal_id} does not exist."},
                    status=status.HTTP_404_NOT_FOUND
                )

            try:
                user_profile_proposal = UserProfileProposal.objects.get(id=user_profile_proposal_id, proposal=proposal)
            except UserProfileProposal.DoesNotExist:
                error_logger.error(
                    f"UserProfileProposal {user_profile_proposal_id} not found for Proposal {proposal_id}. Update attempted by user {request.user.id}.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': user_profile_proposal_id,
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': f"UserProfileProposal with id {user_profile_proposal_id} for Proposal {proposal_id} does not exist."},
                    status=status.HTTP_404_NOT_FOUND
                )

            if proposal.status != 0:  # Assuming '0' is the unvalidated state
                error_logger.error(
                    f"Attempt to update validated UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} by user {request.user.id}.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': user_profile_proposal_id,
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': 'Cannot update a validated proposal.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            if not request.user.is_staff and user_profile_proposal.user != request.user:
                error_logger.error(
                    f"Permission denied: User {request.user.id} attempted to update UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} without authorization.",
                    extra={
                        'user': request.user,
                        'action': 'update',
                        'object_id': user_profile_proposal_id,
                        'object_type': 'UserProfileProposal',
                        'view_name': self.__class__.__name__,
                    }
                )
                return Response(
                    {'error': 'You do not have permission to update this proposal.'},
                    status=status.HTTP_403_FORBIDDEN
                )

            # partial=True becouse the proposal id ('proposal') is required by the model, as it comes inside the
            # user_profile_proposal instead of the request.data
            serializer = self.get_serializer(user_profile_proposal, data=request.data, partial=True)
            serializer.is_valid(raise_exception=True)
            serializer.save()

            info_logger.info(
                f"UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} updated successfully by user {request.user.id}.",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': user_profile_proposal_id,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response(serializer.data)

        except Exception as e:
            error_logger.error(
                f"Error updating UserProfileProposal {user_profile_proposal_id} under Proposal {proposal_id} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'update',
                    'object_id': user_profile_proposal_id,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to update UserProfileProposal'}, status=status.HTTP_400_BAD_REQUEST)


class DeleteUserProfileProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

    @extend_schema(
        summary="Delete a UserProfileProposal",
        description=(
                "Deletes a **UserProfileProposal** by its ID (`pk2`).\n\n"
                "**Access control:**\n"
                "- Authentication required (JWT).\n"
                "- Only staff users can delete a UserProfileProposal.\n"
                "- Requires `proposal_id` (`pk1`) and `user_profile_proposal_id` (`pk2`) in the URL."
        ),
        responses={
            200: OpenApiResponse(
                description="UserProfileProposal deleted successfully.",
                examples=[
                    OpenApiExample(
                        name="Successful deletion",
                        summary="Example of deletion success",
                        value={"message": "UserProfileProposal 10 deleted successfully"},
                        response_only=True,
                        status_codes=["200"]
                    )
                ]
            ),
            403: OpenApiResponse(
                description="Forbidden. User is not staff.",
                examples=[
                    OpenApiExample(
                        name="Permission denied",
                        summary="Non-staff user attempted deletion",
                        value={"error": "Only staff users can delete UserProfileProposals"},
                        response_only=True,
                        status_codes=["403"]
                    )
                ]
            ),
            404: OpenApiResponse(
                description="UserProfileProposal not found.",
                examples=[
                    OpenApiExample(
                        name="Not found",
                        summary="UserProfileProposal does not exist",
                        value={"error": "UserProfileProposal 99 not found"},
                        response_only=True,
                        status_codes=["404"]
                    )
                ]
            ),
            400: OpenApiResponse(
                description="Unexpected error while deleting.",
                examples=[
                    OpenApiExample(
                        name="General deletion error",
                        summary="Unhandled error during deletion",
                        value={"error": "Failed to delete UserProfileProposal"},
                        response_only=True,
                        status_codes=["400"]
                    )
                ]
            )
        },
        operation_id="deleteUserProfileProposal"
    )
    def delete(self, request, pk1, pk2):
        if not request.user.is_staff:
            error_logger.error(
                f"Permission denied: Non-staff user {request.user.id} attempted to delete UserProfileProposal {pk2} from proposal {pk1}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': 'Only staff users can delete UserProfileProposals'}, status=status.HTTP_403_FORBIDDEN)

        try:
            user_profile_proposal = UserProfileProposal.objects.get(id=pk2)
            user_profile_proposal.delete()

            info_logger.info(
                f"UserProfileProposal {pk2} deleted successfully by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'message': f'UserProfileProposal {pk2} deleted successfully'}, status=status.HTTP_200_OK)

        except UserProfileProposal.DoesNotExist:
            error_logger.error(
                f"UserProfileProposal {pk2} not found. Deletion attempted by user {request.user.id}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                }
            )
            return Response({'error': f'UserProfileProposal {pk2} not found'}, status=status.HTTP_404_NOT_FOUND)

        except Exception as e:
            error_logger.error(
                f"Error deleting UserProfileProposal {pk2} by user {request.user.id}: {str(e)}",
                extra={
                    'user': request.user,
                    'action': 'delete',
                    'object_id': pk2,
                    'object_type': 'UserProfileProposal',
                    'view_name': self.__class__.__name__,
                    'stack_trace': traceback.format_exc(),
                }
            )
            return Response({'error': 'Failed to delete UserProfileProposal'}, status=status.HTTP_400_BAD_REQUEST)


