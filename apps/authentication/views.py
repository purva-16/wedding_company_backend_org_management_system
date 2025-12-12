from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework import status
from apps.authentication.serializers import LoginSerializer, LoginResponseSerializer
from apps.authentication.services import AuthenticationService

class AdminLoginView(APIView):
    """
    API endpoint for admin login
    
    Endpoint: POST /api/admin/login
    
    Simple explanation: Like checking into a hotel
    - Give your ID (email)
    - Verify identity (password)
    - Get room key (JWT token)
    
    Request:
    {
        "email": "admin@acme.com",
        "password": "SecurePass123"
    }
    
    Response:
    {
        "message": "Login successful",
        "access_token": "eyJhbGciOiJIUzI1NiIsInR5cCI6IkpXVCJ9...",
        "token_type": "Bearer",
        "expires_in": 1800,
        "user": {
            "email": "admin@acme.com",
            "role": "admin",
            "organization_id": "org_acme_corp_a3f2b8c1",
            "organization_name": "acme_corp"
        }
    }
    """
    
    def post(self, request):
        """
        Handle POST request for login
        
        Flow:
        1. Validate email and password format
        2. Authenticate user
        3. Return JWT token
        """
        
        # Step 1: Validate request data
        serializer = LoginSerializer(data=request.data)
        
        if not serializer.is_valid():
            return Response(
                {
                    "error": "Validation failed",
                    "details": serializer.errors
                },
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Step 2: Authenticate and get token
        auth_service = AuthenticationService()
        
        try:
            result = auth_service.login(
                email=serializer.validated_data['email'],
                password=serializer.validated_data['password']
            )
            
            # Step 3: Return response with token
            return Response(result, status=status.HTTP_200_OK)
            
        except Exception as e:
            # Handle authentication errors
            return Response(
                {
                    "error": "Authentication failed",
                    "message": str(e)
                },
                status=status.HTTP_401_UNAUTHORIZED
            )