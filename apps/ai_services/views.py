"""AI service views."""
from rest_framework import status
from rest_framework.decorators import api_view, permission_classes
from rest_framework.permissions import IsAuthenticated
from rest_framework.response import Response

from .providers import AIProviderFactory


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def generate_travel_content(request):
    """Generate AI-powered travel content.

    Body:
    - prompt: The travel query/prompt
    - provider: Optional provider name (openai, gemini, xai)
    """
    prompt = request.data.get("prompt")
    provider_name = request.data.get("provider")

    if not prompt:
        return Response(
            {"error": "Prompt is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    try:
        provider = AIProviderFactory.get_provider(provider_name)
        content = provider.generate_content(prompt)
        return Response({
            "content": content,
            "provider": provider_name or "default",
            "prompt": prompt
        })
    except ValueError as e:
        return Response({"error": str(e)}, status=status.HTTP_400_BAD_REQUEST)
    except Exception as e:
        return Response(
            {"error": "AI generation failed."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )


@api_view(["GET"])
def list_providers(request):
    """List available AI providers."""
    providers = AIProviderFactory.list_available_providers()
    return Response({
        "available_providers": providers,
        "default_provider": getattr(request, "DEFAULT_AI_PROVIDER", "openai")
    })


@api_view(["POST"])
@permission_classes([IsAuthenticated])
def attraction_recommendations(request):
    """Get AI-powered attraction recommendations.

    Body:
    - city: City name
    - interests: List of interests
    - budget: Budget level (low, medium, high)
    """
    city = request.data.get("city")
    interests = request.data.get("interests", [])
    budget = request.data.get("budget", "medium")

    if not city:
        return Response(
            {"error": "City is required."},
            status=status.HTTP_400_BAD_REQUEST
        )

    interests_str = ", ".join(interests) if interests else "general sightseeing"
    prompt = f"""Recommend 5 must-visit attractions in {city} for someone interested in {interests_str} with a {budget} budget.
    For each attraction, provide:
    1. Name
    2. Brief description (2 sentences)
    3. Why it matches the interests
    4. Estimated cost
    5. Best time to visit

    Format as a JSON-like list."""

    try:
        provider = AIProviderFactory.get_provider()
        content = provider.generate_content(prompt, max_tokens=1000)
        return Response({
            "recommendations": content,
            "city": city,
            "interests": interests,
            "budget": budget
        })
    except Exception as e:
        return Response(
            {"error": "Failed to generate recommendations."},
            status=status.HTTP_503_SERVICE_UNAVAILABLE
        )
