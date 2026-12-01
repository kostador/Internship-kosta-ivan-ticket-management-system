# ticket visibility based on role and authentication
def visible_tickets(queryset, user):

    if not user.is_authenticated:
        return queryset.none()

    if user.role == "EMPLOYEE":
        return queryset.filter(assignee=user)

    if user.role == "ADMIN":
        return queryset

    return queryset.none()