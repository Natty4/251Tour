# """Transport admin."""
# from django.contrib import admin

# from .models import TransportProvider


# @admin.register(TransportProvider)
# class TransportProviderAdmin(admin.ModelAdmin):
#     list_display = [
#         "name", "provider_type", "city", "rating",
#         "price_estimate", "is_active", "updated_at"
#     ]
#     list_filter = ["provider_type", "is_active", "city"]
#     search_fields = ["name", "description", "city"]
#     list_editable = ["is_active"]
#     filter_horizontal = ["attractions"]
#     prepopulated_fields = {"slug": ("name",)}
