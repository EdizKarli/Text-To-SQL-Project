from django.contrib import admin
from django.urls import include, path

admin.site.site_header = "Text-to-SQL feedback: review"
admin.site.site_title = "Text-to-SQL feedback"
admin.site.index_title = "Review and users"

urlpatterns = [
    path("admin/", admin.site.urls),
    path("accounts/", include("django.contrib.auth.urls")),
    path("", include("feedback.urls")),
]
