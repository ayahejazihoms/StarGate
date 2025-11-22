from django.contrib import admin
from .models import SupportTicket, FAQ, PolicyDocument, AssistantMessage

admin.site.register(SupportTicket)
admin.site.register(FAQ)
admin.site.register(PolicyDocument)
admin.site.register(AssistantMessage)
