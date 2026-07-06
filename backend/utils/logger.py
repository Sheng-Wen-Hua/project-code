from django.utils.deprecation import MiddlewareMixin
from reports.models import SysLog
import time

class LogMiddleware(MiddlewareMixin):
    def process_request(self, request):
        request.start_time = time.time()

    def process_response(self, request, response):
        if request.method in ['POST', 'PUT', 'DELETE', 'PATCH'] and request.user.is_authenticated:
            try:
                SysLog.objects.create(
                    operator=request.user,
                    operation_type=request.method,
                    content=f"{request.path} {str(request.body)}",
                    ip_address=request.META.get('REMOTE_ADDR')
                )
            except:
                pass
        return response