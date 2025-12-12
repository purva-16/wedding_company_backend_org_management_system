from django.http import JsonResponse
from django.utils.deprecation import MiddlewareMixin
from apps.authentication.services import AuthenticationService

class JWTAuthenticationMiddleware(MiddlewareMixin):
    """
    Middleware to validate JWT tokens on protected routes
    
    Routes that DON'T need authentication:
    - /api/admin/login (login endpoint)
    - /api/org/create (anyone can create org)
    - /api/org/get (anyone can view org)
    - /health/ (health check)
    - /api/ (API root)
    - / (frontend)
    
    Routes that NEED authentication:
    - /api/org/update (only org admin)
    - /api/org/delete (only org admin)
    """
    
    # Routes that don't need authentication
    EXEMPT_PATHS = [
        '/api/admin/login',
        '/api/org/create',
        '/api/org/get',
        '/health/',
        '/api/',
        '/',
        '/admin/',  # Django admin
    ]
    
    def __init__(self, get_response):
        self.get_response = get_response
        self.auth_service = AuthenticationService()
        super().__init__(get_response)
    
    def process_request(self, request):
        """
        Process each request before it reaches the view
        
        Steps:
        1. Check if path needs authentication
        2. Extract Authorization header
        3. Validate token
        4. Add user to request
        """
        
        # Step 1: Check if this path needs authentication
        if self._is_exempt_path(request.path):
            return None  # Skip authentication
        
        # Step 2: Get Authorization header
        auth_header = request.META.get('HTTP_AUTHORIZATION', '')
        
        if not auth_header:
            return self._unauthorized_response("Authorization header missing")
        
        # Step 3: Extract token (format: "Bearer <token>")
        try:
            scheme, token = auth_header.split()
            if scheme.lower() != 'bearer':
                return self._unauthorized_response("Invalid authorization scheme. Use: Bearer <token>")
        except ValueError:
            return self._unauthorized_response("Invalid authorization header format. Use: Bearer <token>")
        
        # Step 4: Validate token
        user_data = self.auth_service.validate_token(token)
        
        if not user_data:
            return self._unauthorized_response("Invalid or expired token")
        
        # Step 5: Add user data to request (available in views)
        request.user_data = user_data
        
        return None  # Continue to view
    
    def _is_exempt_path(self, path: str) -> bool:
        """
        Check if path doesn't need authentication
        
        Example:
        - /api/admin/login → True (exempt)
        - /api/org/create → True (exempt)
        - /api/org/update → False (needs auth)
        """
        
        for exempt_path in self.EXEMPT_PATHS:
            if path.startswith(exempt_path):
                return True
        return False
    
    def _unauthorized_response(self, message: str):
        """
        Return 401 Unauthorized response
        
        Consistent error format for authentication failures
        """
        
        return JsonResponse(
            {
                "error": "Unauthorized",
                "message": message
            },
            status=401
        )