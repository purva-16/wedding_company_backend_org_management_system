from django.shortcuts import render

def frontend_view(request):
    """
    Serve the frontend HTML page
    
    This view renders the index.html from the frontend/ folder
    when user visits http://localhost:8000/
    """
    return render(request, 'index.html')