from rest_framework import serializers

class LoginSerializer(serializers.Serializer):
    """
    Validates login credentials
    
    Simple form with email and password
    """
    
    email = serializers.EmailField(
        required=True,
        help_text="Admin email address"
    )
    password = serializers.CharField(
        required=True,
        write_only=True,
        help_text="Admin password"
    )


class LoginResponseSerializer(serializers.Serializer):
    """
    Formats login response
    
    Returns token and user information
    """
    
    message = serializers.CharField()
    access_token = serializers.CharField()
    token_type = serializers.CharField()
    expires_in = serializers.IntegerField()
    user = serializers.DictField()