from rest_framework.decorators import api_view
from rest_framework.response import Response
from rest_framework import status
from .models import blk, main_current, pg_current, ke_current
from .serializers import blkSerializer  

@api_view(['GET'])
def get_building_status(request, building_name):
    try:
        building_map = {
            "main": main_current,
            "pg": pg_current,
            "ke": ke_current
        }
        
        if building_name not in building_map:
            return Response({"error": "Invalid building name"}, status=400)

        current_model = building_map[building_name]
        current_obj = current_model.objects.get(id=1)

        return Response({
            "profile_name": current_obj.name,
            "updated_at": current_obj.updated_at,
        })
    
    except Exception as e:
        return Response({"error": str(e)}, status=500)
    
@api_view(['GET'])
def get_profile_bells(request, profile_name):
    try:
        profile = blk.objects.get(name=profile_name)
        serializer = blkSerializer(profile)
        return Response(serializer.data)
    except blk.DoesNotExist:
        return Response({"error": "Profile not found"}, status=404)
    except Exception as e:
        return Response({"error": str(e)}, status=500)

# @api_view(['GET'])
# def get_amp_status(request):
    

        