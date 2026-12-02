# ticket visibility based on role and authentication
def visible_tickets(queryset, user):
    """
    Restrict a ticket queryset according to the user's role.

    Args:
        queryset: Initial queryset of tickets.
        user: Authenticated user requesting the tickets.

    Returns:
        QuerySet: Tickets accessible to the given user.
    """
    if not user.is_authenticated:
        return queryset.none()

    if user.role == "EMPLOYEE":
        return queryset.filter(assignee=user)

    if user.role == "ADMIN":
        return queryset

    return queryset.none()