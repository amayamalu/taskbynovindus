from rest_framework import serializers
from .models import Task
class TaskSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = '__all__'
        read_only_fields = ('assigned_to',)
class TaskUpdateSerializer(serializers.ModelSerializer):
    class Meta:
        model = Task
        fields = ('status', 'completion_report', 'worked_hours')
    def validate(self, data):
        status = data.get('status', None)
        report = data.get('completion_report', None)
        hours = data.get('worked_hours', None)
        if status == 'COMPLETED':
            if not report:
                raise serializers.ValidationError({'completion_report': 'Completion report is required when marking as Completed.'})
            if hours is None:
                raise serializers.ValidationError({'worked_hours': 'Worked hours is required when marking as Completed.'})
            try:
                if float(hours) < 0:
                    raise serializers.ValidationError({'worked_hours': 'Worked hours cannot be negative.'})
            except (TypeError, ValueError):
                raise serializers.ValidationError({'worked_hours': 'Worked hours must be a number.'})
        return data
