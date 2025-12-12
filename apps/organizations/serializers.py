from rest_framework import serializers
import re

class OrganizationCreateSerializer(serializers.Serializer):
    """
    Validates data for creating organization
    
    Simple explanation: This is like a form checker that:
    - Makes sure all required fields are filled
    - Validates format (email looks like email, etc.)
    - Gives clear error messages if something is wrong
    
    Why use serializers?
    - Automatic validation
    - Clear error messages
    - Security (prevents invalid data)
    """
    
    organization_name = serializers.CharField(
        min_length=3,
        max_length=50,
        required=True,
        help_text="Organization name (3-50 characters, alphanumeric, hyphens, underscores)"
    )
    email = serializers.EmailField(
        required=True,
        help_text="Admin email address"
    )
    password = serializers.CharField(
        min_length=8,
        max_length=128,
        write_only=True,  # Don't include in response
        required=True,
        help_text="Password (minimum 8 characters)"
    )
    
    def validate_organization_name(self, value):
        """
        Custom validation for organization name
        
        Rules:
        - Only letters, numbers, hyphens, underscores
        - Converted to lowercase for consistency
        """
        
        if not re.match(r'^[a-zA-Z0-9_-]+$', value):
            raise serializers.ValidationError(
                "Organization name can only contain letters, numbers, hyphens, and underscores"
            )
        
        return value.lower()
    
    def validate_password(self, value):
        """
        Custom password validation
        
        Rules:
        - Minimum 8 characters
        - At least one uppercase letter
        - At least one lowercase letter
        - At least one digit
        
        Why these rules?
        - Makes passwords harder to guess
        - Industry standard for password complexity
        """
        
        if len(value) < 8:
            raise serializers.ValidationError("Password must be at least 8 characters long")
        
        if not any(c.isupper() for c in value):
            raise serializers.ValidationError("Password must contain at least one uppercase letter")
        
        if not any(c.islower() for c in value):
            raise serializers.ValidationError("Password must contain at least one lowercase letter")
        
        if not any(c.isdigit() for c in value):
            raise serializers.ValidationError("Password must contain at least one digit")
        
        return value


class OrganizationResponseSerializer(serializers.Serializer):
    """
    Formats organization data for API response
    
    What gets shown to the user
    """
    
    organization_name = serializers.CharField()
    organization_id = serializers.CharField()
    collection_name = serializers.CharField()
    status = serializers.CharField()
    created_at = serializers.CharField()
    updated_at = serializers.CharField(required=False)


class OrganizationUpdateSerializer(serializers.Serializer):
    """
    Validates data for updating organization
    """
    
    organization_name = serializers.CharField(
        min_length=3,
        max_length=50,
        required=True
    )
    email = serializers.EmailField(required=True)
    password = serializers.CharField(
        min_length=8,
        write_only=True,
        required=True
    )
    
    def validate_organization_name(self, value):
        if not re.match(r'^[a-zA-Z0-9_-]+$', value):
            raise serializers.ValidationError(
                "Organization name can only contain letters, numbers, hyphens, and underscores"
            )
        return value.lower()


class OrganizationDeleteSerializer(serializers.Serializer):
    """
    Validates organization name for deletion
    """
    
    organization_name = serializers.CharField(required=True)