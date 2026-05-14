# """Review admin with moderation tools."""
# from django.contrib import admin
# from django.utils.html import format_html
# from django.utils import timezone
# from django.urls import reverse
# from django.db.models import Count, Avg, Q
# from .models import Review, ReviewReport, ReviewHelpful


# class ReviewReportInline(admin.TabularInline):
#     model = ReviewReport
#     extra = 0
#     readonly_fields = ["reporter", "reason", "details", "resolved"]
#     can_delete = False
    
#     def has_add_permission(self, request, obj=None):
#         return False


# @admin.register(Review)
# class ReviewAdmin(admin.ModelAdmin):
#     """Comprehensive review management with moderation."""
    
#     list_display = [
#         "user_preview", "content_type_icon", "rating_stars",
#         "title_preview", "status_badge", "helpful_count",
#         "report_count", "created_at", "moderation_actions"
#     ]
#     list_filter = [
#         "status", "content_type", "rating",
#         "is_verified_visit", "is_featured",
#         "created_at"
#     ]
#     search_fields = [
#         "title", "body", "user__email",
#         "user__username"
#     ]
#     readonly_fields = [
#         "id", "user", "content_type", "object_id",
#         "ip_address", "user_agent",
#         "created_at", "updated_at",
#         "helpful_count", "not_helpful_count",
#         "report_count"
#     ]
#     list_per_page = 50
#     list_select_related = ["user", "content_type"]
#     inlines = [ReviewReportInline]
#     actions = [
#         "approve_reviews",
#         "reject_reviews",
#         "flag_for_review",
#         "mark_as_spam",
#         "feature_reviews",
#         "unfeature_reviews"
#     ]
    
#     fieldsets = (
#         ("Review Info", {
#             "fields": (
#                 "id", "user", "content_type", "object_id",
#                 "status", "is_featured", "is_verified_visit"
#             )
#         }),
#         ("Content", {
#             "fields": ("title", "body", "rating", "sub_ratings"),
#             "classes": ("wide",)
#         }),
#         ("Visit Details", {
#             "fields": ("visit_type", "visit_date"),
#             "classes": ("collapse",)
#         }),
#         ("Media", {
#             "fields": ("images",),
#             "classes": ("collapse",)
#         }),
#         ("Engagement", {
#             "fields": (
#                 "helpful_count", "not_helpful_count",
#                 "report_count"
#             ),
#             "classes": ("collapse",)
#         }),
#         ("Admin Response", {
#             "fields": (
#                 "admin_response", "admin_response_by",
#                 "admin_response_at"
#             ),
#             "classes": ("collapse",)
#         }),
#         ("Moderation", {
#             "fields": (
#                 "moderated_by", "moderated_at",
#                 "moderation_notes"
#             ),
#             "classes": ("collapse",)
#         }),
#         ("Technical", {
#             "fields": ("ip_address", "user_agent"),
#             "classes": ("collapse",)
#         }),
#     )
    
#     def get_queryset(self, request):
#         return super().get_queryset(request).select_related(
#             'user', 'content_type'
#         ).annotate(
#             report_count_annotated=Count('reports', filter=Q(reports__resolved=False))
#         )
    
#     def user_preview(self, obj):
#         if obj.user:
#             url = reverse('admin:users_user_change', args=[obj.user.id])
#             return format_html(
#                 '<a href="{}"><strong>{}</strong></a><br>'
#                 '<small style="color: #666;">{}</small>',
#                 url, obj.user.username, obj.user.email
#             )
#         return "Anonymous"
#     user_preview.short_description = "User"
#     user_preview.admin_order_field = "user__username"
    
#     def content_type_icon(self, obj):
#         icons = {
#             'attraction': '🏛️',
#             'accommodation': '🏨',
#             'transport': '🚇',
#         }
#         icon = icons.get(obj.content_type.model, '📝')
#         return format_html(
#             '{} <span style="color: #666;">{}</span>',
#             icon, obj.content_type.model.title()
#         )
#     content_type_icon.short_description = "Type"
#     content_type_icon.admin_order_field = "content_type__model"
    
#     def rating_stars(self, obj):
#         stars = "★" * int(round(float(obj.rating)))
#         empty = "☆" * (5 - int(round(float(obj.rating))))
#         return format_html(
#             '<span style="color: #f0ad4e; font-size: 16px;">{}</span>'
#             '<span style="color: #ccc;">{}</span> '
#             '<small style="color: #666;">{}</small>',
#             stars, empty, round(float(obj.rating), 1)
#         )
#     rating_stars.short_description = "Rating"
#     rating_stars.admin_order_field = "rating"
    
#     def title_preview(self, obj):
#         if obj.title:
#             return obj.title[:100] + "..." if len(obj.title) > 100 else obj.title
#         return format_html(
#             '<span style="color: #999;">No title</span>'
#         )
#     title_preview.short_description = "Title"
    
#     def status_badge(self, obj):
#         colors = {
#             'pending': '#f0ad4e',
#             'approved': '#5cb85c',
#             'rejected': '#d9534f',
#             'flagged': '#f0ad4e',
#             'spam': '#d9534f'
#         }
#         color = colors.get(obj.status, '#999')
#         return format_html(
#             '<span style="display: inline-block; padding: 4px 8px; '
#             'background: {}; color: white; border-radius: 12px; '
#             'font-size: 12px; font-weight: 500;">{}</span>',
#             color, obj.get_status_display()
#         )
#     status_badge.short_description = "Status"
#     status_badge.admin_order_field = "status"
    
#     def moderation_actions(self, obj):
#         if obj.status in ['pending', 'flagged']:
#             return format_html(
#                 '<a class="button" href="{}" style="background: #5cb85c; '
#                 'color: white; padding: 4px 8px; border-radius: 4px; '
#                 'margin-right: 4px;">Approve</a>'
#                 '<a class="button" href="#" style="background: #d9534f; '
#                 'color: white; padding: 4px 8px; border-radius: 4px;">Reject</a>',
#                 reverse('admin:approve_review', args=[obj.id])
#             )
#         return "-"
#     moderation_actions.short_description = "Actions"
    
#     # Custom admin actions
#     def approve_reviews(self, request, queryset):
#         updated = queryset.filter(
#             status__in=['pending', 'flagged']
#         ).update(
#             status='approved',
#             moderated_by=request.user,
#             moderated_at=timezone.now()
#         )
#         self.message_user(request, f"{updated} reviews approved.")
#     approve_reviews.short_description = "✅ Approve selected reviews"
    
#     def reject_reviews(self, request, queryset):
#         updated = queryset.filter(
#             status__in=['pending', 'flagged']
#         ).update(
#             status='rejected',
#             moderated_by=request.user,
#             moderated_at=timezone.now()
#         )
#         self.message_user(request, f"{updated} reviews rejected.")
#     reject_reviews.short_description = "❌ Reject selected reviews"
    
#     def flag_for_review(self, request, queryset):
#         updated = queryset.update(status='flagged')
#         self.message_user(request, f"{updated} reviews flagged for review.")
#     flag_for_review.short_description = "🏴 Flag for review"
    
#     def mark_as_spam(self, request, queryset):
#         updated = queryset.update(
#             status='spam',
#             moderated_by=request.user,
#             moderated_at=timezone.now()
#         )
#         self.message_user(request, f"{updated} reviews marked as spam.")
#     mark_as_spam.short_description = "🗑️ Mark as spam"
    
#     def feature_reviews(self, request, queryset):
#         updated = queryset.update(is_featured=True)
#         self.message_user(request, f"{updated} reviews featured.")
#     feature_reviews.short_description = "⭐ Feature selected reviews"
    
#     def unfeature_reviews(self, request, queryset):
#         updated = queryset.update(is_featured=False)
#         self.message_user(request, f"{updated} reviews unfeatured.")
#     unfeature_reviews.short_description = "Unfeature selected reviews"
    
#     class Media:
#         css = {
#             'all': ('admin/css/review_admin.css',)
#         }
#         js = ('admin/js/review_admin.js',)


# @admin.register(ReviewReport)
# class ReviewReportAdmin(admin.ModelAdmin):
#     list_display = [
#         "review_preview", "reporter", "reason",
#         "resolved", "created_at"
#     ]
#     list_filter = ["resolved", "reason"]
#     readonly_fields = ["review", "reporter", "reason", "details"]
    
#     def review_preview(self, obj):
#         if obj.review:
#             return format_html(
#                 '<a href="{}">{}</a>',
#                 reverse('admin:reviews_review_change', args=[obj.review.id]),
#                 str(obj.review)[:100]
#             )
#         return "-"
#     review_preview.short_description = "Review"