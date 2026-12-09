"""Template context available on every page."""


def currency(request):
    user = getattr(request, "user", None)
    code = "PKR"
    if user is not None and user.is_authenticated:
        profile = getattr(user, "profile", None)
        if profile is not None:
            code = profile.currency
    return {"currency": code}
