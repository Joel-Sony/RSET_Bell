from rest_framework import serializers
from .models import *

class blkSerializer(serializers.ModelSerializer):
    class Meta:
        model = blk
        fields = '__all__'
    