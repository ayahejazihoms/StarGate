from django.contrib import admin
from .models import User, UserPIN, NotificationPreference, UserLanguagePreference, Message,Chat ,FAQ

admin.site.register(User)
admin.site.register(UserPIN)
admin.site.register(NotificationPreference)
admin.site.register(UserLanguagePreference)
admin.site.register( Message)
admin.site.register(Chat)
admin.site.register(FAQ)
 
 
