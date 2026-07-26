from functools import wraps
from django.contrib.auth.mixins import LoginRequiredMixin, AccessMixin
from django.core.exceptions import PermissionDenied
from django.contrib.auth.decorators import login_required

class RoleRequiredMixin(LoginRequiredMixin, AccessMixin):
    """
    CBV mixin that allows access only to users who have specific roles.
    """
    allowed_roles = []

    def dispatch(self, request, *args, **kwargs):
        # 1. Verify user is authenticated (handled by LoginRequiredMixin structure)
        if not request.user.is_authenticated:
            return self.handle_no_permission()
        
        # 2. Verify user has the required role
        if not hasattr(request.user, 'role') or request.user.role not in self.allowed_roles:
            raise PermissionDenied("No tienes permisos suficientes para acceder a esta sección.")
            
        return super().dispatch(request, *args, **kwargs)


def role_required(allowed_roles):
    """
    Decorator for Function-Based Views that checks whether the user has one of the allowed roles.
    """
    def decorator(view_func):
        @login_required
        @wraps(view_func)
        def _wrapped_view(request, *args, **kwargs):
            if not hasattr(request.user, 'role') or request.user.role not in allowed_roles:
                raise PermissionDenied("No tienes permisos suficientes para acceder a esta sección.")
            return view_func(request, *args, **kwargs)
        return _wrapped_view
    return decorator
