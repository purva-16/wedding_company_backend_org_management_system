from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.organizations.serializers import (
    OrganizationCreateSerializer,
    OrganizationResponseSerializer,
    OrganizationUpdateSerializer,
    OrganizationDeleteSerializer
)
from apps.organizations.services import OrganizationService
from rest_framework.exceptions import ValidationError, PermissionDenied, NotFound

class OrganizationCreateView(APIView):
    """
    API endpoint to create new organization
    
    Endpoint: POST /api/org/create
    
    Simple explanation: This is like a reception desk where:
    - Customer fills out registration form
    - Receptionist checks the form
    - If valid, creates account
    - Returns confirmation
    
    Request:
    {
        "organization_name": "acme_corp",
        "email": "admin@acme.com",
        "password": "SecurePass123"
    }
    
    Response:
    {
        "message": "Organization created successfully",
        "organization": {...},
        "admin": {...}
    }
    """
    
    def post(self, request):
        """
        Handle POST request to create organization
        
        Flow:
        1. Validate incoming data
        2. Call service to create organization
        3. Return response
        """
        
        # Step 1: Validate request data
        serializer = OrganizationCreateSerializer(data=request.data)
        
        if not serializer.is_valid():
            # Return validation errors
            return Response(
                {
                    "error": "Validation failed",
                    "details": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Step 2: Create organization
            service = OrganizationService()
            result = service.create_organization(
                organization_name=serializer.validated_data['organization_name'],
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password']
            )
            
            # Step 3: Return success response
            return Response(result, status=status.HTTP_201_CREATED)
            
        except ValidationError as e:
            return Response(
                {
                    "error": "Validation failed",
                    "message": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {
                    "error": "Internal server error",
                    "message": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class OrganizationGetView(APIView):
    """
    API endpoint to get organization details
    
    Endpoint: GET /api/org/get?organization_name=acme_corp
    
    Simple explanation: Like looking up a company in a directory
    
    Response:
    {
        "organization_name": "acme_corp",
        "organization_id": "org_acme_corp_a3f2b8c1",
        "collection_name": "org_acme_corp_a3f2b8c1",
        "status": "active",
        "created_at": "2024-01-01T00:00:00"
    }
    """
    
    def get(self, request):
        """
        Handle GET request to retrieve organization
        
        Query parameter: organization_name
        """
        
        # Get organization_name from query parameters
        organization_name = request.query_params.get('organization_name')
        
        if not organization_name:
            return Response(
                {
                    "error": "Missing parameter",
                    "message": "organization_name is required"
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Get organization
            service = OrganizationService()
            result = service.get_organization(organization_name)
            
            return Response(result, status=status.HTTP_200_OK)
            
        except NotFound as e:
            return Response(
                {
                    "error": "Not found",
                    "message": str(e)
                },
                status=status.HTTP_404_NOT_FOUND
            )
        except Exception as e:
            return Response(
                {
                    "error": "Internal server error",
                    "message": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class OrganizationUpdateView(APIView):
    """
    API endpoint to update organization
    
    Endpoint: PUT /api/org/update
    Headers: Authorization: Bearer <token>
    
    Simple explanation: Like renaming a company and moving to new office
    
    REQUIRES AUTHENTICATION: Only the organization's admin can update
    
    Request:
    {
        "organization_name": "new_acme_corp",
        "email": "admin@acme.com",
        "password": "SecurePass123"
    }
    """
    
    def put(self, request):
        """
        Handle PUT request to update organization
        
        User data is available from middleware: request.user_data
        """
        
        # Get current user from middleware
        if not hasattr(request, 'user_data'):
            return Response(
                {
                    "error": "Unauthorized",
                    "message": "Authentication required. Please login first."
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Validate request data
        serializer = OrganizationUpdateSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    "error": "Validation failed",
                    "details": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Update organization
            service = OrganizationService()
            result = service.update_organization(
                old_name=request.user_data['organization_name'],
                new_name=serializer.validated_data['organization_name'],
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password'],
                current_user_org_id=request.user_data['organization_id']
            )
            
            return Response(result, status=status.HTTP_200_OK)
            
        except NotFound as e:
            return Response(
                {
                    "error": "Not found",
                    "message": str(e)
                },
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as e:
            return Response(
                {
                    "error": "Permission denied",
                    "message": str(e)
                },
                status=status.HTTP_403_FORBIDDEN
            )
        except ValidationError as e:
            return Response(
                {
                    "error": "Validation failed",
                    "message": str(e)
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        except Exception as e:
            return Response(
                {
                    "error": "Internal server error",
                    "message": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )


class OrganizationDeleteView(APIView):
    """
    API endpoint to delete organization
    
    Endpoint: DELETE /api/org/delete
    Headers: Authorization: Bearer <token>
    
    Simple explanation: Like closing a company permanently
    
    REQUIRES AUTHENTICATION: Only the organization's admin can delete
    
    Request:
    {
        "organization_name": "acme_corp"
    }
    """
    
    def delete(self, request):
        """
        Handle DELETE request to remove organization
        """
        
        # Check authentication
        if not hasattr(request, 'user_data'):
            return Response(
                {
                    "error": "Unauthorized",
                    "message": "Authentication required. Please login first."
                },
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        # Validate request
        serializer = OrganizationDeleteSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    "error": "Validation failed",
                    "details": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        try:
            # Delete organization
            service = OrganizationService()
            result = service.delete_organization(
                organization_name=serializer.validated_data['organization_name'],
                current_user_org_id=request.user_data['organization_id']
            )
            
            return Response(result, status=status.HTTP_200_OK)
            
        except NotFound as e:
            return Response(
                {
                    "error": "Not found",
                    "message": str(e)
                },
                status=status.HTTP_404_NOT_FOUND
            )
        except PermissionDenied as e:
            return Response(
                {
                    "error": "Permission denied",
                    "message": str(e)
                },
                status=status.HTTP_403_FORBIDDEN
            )
        except Exception as e:
            return Response(
                {
                    "error": "Internal server error",
                    "message": str(e)
                },
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )