def assign_branch_by_area(order):
    if not order.area:
        return False

    from orders.models import DeliveryBranch

    area_normalized = order.area.strip().lower()

    branches = DeliveryBranch.objects.all()
    for branch in branches:
        if branch.coverage_areas:
            # دعم كل من JSONField أو CharField مفصول بفواصل
            if isinstance(branch.coverage_areas, str):
                areas = [a.strip().lower() for a in branch.coverage_areas.split(',')]
            else:
                areas = [a.strip().lower() for a in branch.coverage_areas]

            if area_normalized in areas:
                order.delivery_branch = branch
                order.delivery_company = branch.company
                order.save()
                return True

    return False
