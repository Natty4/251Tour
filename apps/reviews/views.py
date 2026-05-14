"""Reviews views."""
from rest_framework import generics, permissions, status, viewsets
from rest_framework.decorators import action
from rest_framework.response import Response
from django.contrib.contenttypes.models import ContentType
from django.shortcuts import get_object_or_404
from django.db.models import Avg, Count, Q
from django.core.cache import cache
from django.utils import timezone

from .models import Review, ReviewHelpful, ReviewReport
from .serializers import ReviewSerializer, ReviewListSerializer


class ReviewViewSet(viewsets.ModelViewSet):
    """Unified review viewset for all content types."""
    serializer_class = ReviewSerializer
    permission_classes = [permissions.IsAuthenticatedOrReadOnly]
    
    def get_queryset(self):
        """Filter reviews by content type and object."""
        queryset = Review.objects.filter(
            is_deleted=False,
            status='approved'
        ).select_related('user', 'content_type')
        
        # Filter by content type
        content_type = self.request.query_params.get('content_type')
        if content_type:
            queryset = queryset.filter(content_type__model=content_type)
        
        # Filter by object ID
        object_id = self.request.query_params.get('object_id')
        if object_id:
            queryset = queryset.filter(object_id=object_id)
        
        # Filter by user
        user_id = self.request.query_params.get('user_id')
        if user_id:
            queryset = queryset.filter(user_id=user_id)
        
        # Filter by rating
        min_rating = self.request.query_params.get('min_rating')
        if min_rating:
            queryset = queryset.filter(rating__gte=min_rating)
        
        return queryset.order_by('-created_at')
    
    def perform_create(self, serializer):
        """Create review with user and IP."""
        serializer.save(
            user=self.request.user,
            ip_address=self.get_client_ip(self.request),
            user_agent=self.request.META.get('HTTP_USER_AGENT', '')
        )
    
    def perform_update(self, serializer):
        """Update review."""
        serializer.save()
    
    def perform_destroy(self, instance):
        """Soft delete review."""
        instance.soft_delete()
    
    @action(detail=False, methods=['get'])
    def stats(self, request):
        """Get review statistics for a content object."""
        content_type = request.query_params.get('content_type')
        object_id = request.query_params.get('object_id')
        
        if not content_type or not object_id:
            return Response(
                {'error': 'content_type and object_id are required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ct = get_object_or_404(ContentType, model=content_type)
        
        queryset = Review.objects.filter(
            content_type=ct,
            object_id=object_id,
            is_deleted=False,
            status='approved'
        )
        
        stats = queryset.aggregate(
            avg_rating=Avg('rating'),
            total_reviews=Count('id')
        )
        
        distribution = {}
        for i in range(1, 6):
            distribution[str(i)] = queryset.filter(
                rating__gte=i, rating__lt=i+1
            ).count()
        
        return Response({
            'average_rating': round(float(stats['avg_rating'] or 0), 2),
            'total_reviews': stats['total_reviews'],
            'rating_distribution': distribution,
            'verified_reviews': queryset.filter(is_verified_visit=True).count(),
            'featured_reviews': queryset.filter(is_featured=True).count(),
        })
    
    @action(detail=True, methods=['post'])
    def helpful(self, request, pk=None):
        """Mark a review as helpful or not helpful."""
        review = self.get_object()
        user = request.user
        
        if not user.is_authenticated:
            return Response(
                {'error': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        is_helpful = request.data.get('is_helpful', True)
        
        # Check if user already voted
        vote, created = ReviewHelpful.objects.get_or_create(
            review=review,
            user=user,
            defaults={'is_helpful': is_helpful}
        )
        
        if not created:
            # Update existing vote
            if vote.is_helpful != is_helpful:
                # Reverse previous vote
                if vote.is_helpful:
                    review.helpful_count = models.F('helpful_count') - 1
                    review.not_helpful_count = models.F('not_helpful_count') + 1
                else:
                    review.helpful_count = models.F('helpful_count') + 1
                    review.not_helpful_count = models.F('not_helpful_count') - 1
                review.save()
            
            vote.is_helpful = is_helpful
            vote.save()
        
        return Response({
            'helpful_count': review.helpful_count,
            'not_helpful_count': review.not_helpful_count,
            'user_vote': is_helpful
        })
    
    @action(detail=True, methods=['post'])
    def report(self, request, pk=None):
        """Report a review."""
        review = self.get_object()
        user = request.user
        
        if not user.is_authenticated:
            return Response(
                {'error': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        reason = request.data.get('reason', '')
        details = request.data.get('details', '')
        
        if not reason:
            return Response(
                {'error': 'Reason is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        # Check for duplicate reports
        existing = ReviewReport.objects.filter(
            review=review,
            reporter=user
        ).first()
        
        if existing:
            return Response(
                {'error': 'You have already reported this review'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        ReviewReport.objects.create(
            review=review,
            reporter=user,
            reason=reason,
            details=details
        )
        
        # Update report count
        review.report_count = models.F('report_count') + 1
        review.save()
        
        # Auto-flag if too many reports
        if review.report_count >= 3:
            review.flag_for_review()
        
        return Response({'message': 'Review reported successfully'})
    
    @action(detail=False, methods=['get'])
    def my_reviews(self, request):
        """Get current user's reviews."""
        if not request.user.is_authenticated:
            return Response(
                {'error': 'Authentication required'},
                status=status.HTTP_401_UNAUTHORIZED
            )
        
        reviews = self.get_queryset().filter(user=request.user)
        serializer = self.get_serializer(reviews, many=True)
        return Response(serializer.data)
    
    @staticmethod
    def get_client_ip(request):
        x_forwarded_for = request.META.get('HTTP_X_FORWARDED_FOR')
        if x_forwarded_for:
            return x_forwarded_for.split(',')[0].strip()
        return request.META.get('REMOTE_ADDR')


class ReviewModerationView(generics.GenericAPIView):
    """Admin review moderation view."""
    permission_classes = [permissions.IsAdminUser]
    serializer_class = ReviewSerializer
    
    def get_queryset(self):
        return Review.objects.filter(is_deleted=False).select_related(
            'user', 'content_type'
        )
    
    def get(self, request):
        """Get pending and flagged reviews."""
        status_filter = request.query_params.get('status', 'pending')
        
        queryset = self.get_queryset().filter(status=status_filter)
        
        page = self.paginate_queryset(queryset)
        if page is not None:
            serializer = self.get_serializer(page, many=True)
            return self.get_paginated_response(serializer.data)
        
        serializer = self.get_serializer(queryset, many=True)
        return Response(serializer.data)
    
    def post(self, request):
        """Bulk approve/reject reviews."""
        review_ids = request.data.get('review_ids', [])
        action = request.data.get('action', 'approve')
        
        if not review_ids:
            return Response(
                {'error': 'review_ids is required'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        reviews = self.get_queryset().filter(id__in=review_ids)
        
        if action == 'approve':
            for review in reviews:
                review.approve(moderator=request.user)
            message = f"{len(reviews)} reviews approved"
        elif action == 'reject':
            for review in reviews:
                review.reject(moderator=request.user)
            message = f"{len(reviews)} reviews rejected"
        elif action == 'spam':
            reviews.update(
                status='spam',
                moderated_by=request.user,
                moderated_at=timezone.now()
            )
            message = f"{len(reviews)} reviews marked as spam"
        else:
            return Response(
                {'error': 'Invalid action'},
                status=status.HTTP_400_BAD_REQUEST
            )
        
        return Response({'message': message})