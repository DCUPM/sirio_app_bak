import traceback

from rest_framework import generics
from rest_framework import status
from rest_framework.generics import ListAPIView
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework_simplejwt.authentication import JWTAuthentication

from user_app.serializers import *
from user_app.utils import *

class ListProposalView(APIView):
    permission_classes = [IsAuthenticated]
    authentication_classes = [JWTAuthentication]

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


