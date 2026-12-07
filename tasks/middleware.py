class AnonymousAccount:
    pk = None
    id = None
    username = ""
    email = ""
    is_active = False
    is_authenticated = False
    is_anonymous = True

    def __str__(self):
        return "Anonymous account"


class TaskForgeAccountMiddleware:
    """Attach a TaskForge account from its own session key; preserve Admin auth."""
    def __init__(self, get_response):
        self.get_response = get_response

    def __call__(self, request):
        if not request.path.startswith("/admin/"):
            account_id = request.session.get("taskforge_account_id")
            if account_id:
                from .models import UserAccount
                request.user = UserAccount.objects.filter(pk=account_id, is_active=True).first() or AnonymousAccount()
                if not request.user.is_authenticated:
                    request.session.pop("taskforge_account_id", None)
            else:
                request.user = AnonymousAccount()
        return self.get_response(request)
