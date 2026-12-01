from rest_framework import serializers
from .models import Sprint


class SprintSerializer(serializers.ModelSerializer):

    class Meta:
        model = Sprint

        # fields to be exposed in API
        fields = (
            'id',
            'name',
            'description',
            'start_date',
            'end_date',
            'status',
            'created_by',
            'created_at',
            'updated_at',
        )

        # these fields should not be modified by clients
        read_only_fields = (
            'id',
            'status', # we use a dedicated endpoint for closing sprints
            'created_by',
            'created_at',
            'updated_at',
        )

    # TODO validation checks