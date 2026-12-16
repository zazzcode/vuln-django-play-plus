from django.db.models import FilteredRelation, Q


def build_relations(thresholds):
    return {
        name: FilteredRelation(
            'option',
            condition=Q(option__votes__gte=int(value)),
        )
        for name, value in thresholds.items()
    }
